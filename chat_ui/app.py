import os
import sys
import threading
import traceback
from datetime import datetime

import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

# Add parent directory to sys.path to allow importing from root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Load environment variables from .env file at the project root
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from rag_config import RAGConfig  # noqa: E402

app = Flask(__name__, template_folder='templates', static_folder='static')

# Upload limits
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'xlsx', 'xls', 'json'}
app.config['MAX_CONTENT_LENGTH'] = int(os.environ.get('MAX_UPLOAD_MB', '50')) * 1024 * 1024

# Hybrid mode: which provider serves each mode
_startup_provider = os.environ.get('AI_PROVIDER', 'openrouter').lower()
CLOUD_PROVIDER = os.environ.get(
    'CLOUD_PROVIDER',
    _startup_provider if _startup_provider in ('openai', 'openrouter') else 'openrouter'
).lower()
LOCAL_PROVIDER = 'ollama'
MODE_TO_PROVIDER = {'cloud': CLOUD_PROVIDER, 'local': LOCAL_PROVIDER}

# Serializes indexing and mode switches (shared RAG instance + files on disk)
rag_lock = threading.Lock()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_docs_folder():
    """Docs folder, identical for every provider."""
    return RAGConfig.from_env(CLOUD_PROVIDER).docs_folder


def make_rag(provider):
    from rag_system import RAGSystem
    return RAGSystem(RAGConfig.from_env(provider))


def activate(provider, rebuild=False):
    """Create and initialize a RAG instance for `provider`, then publish it."""
    rag = make_rag(provider)
    ready = bool(rag.initialize(rebuild=rebuild))
    app.config['RAG_INSTANCE'] = rag
    app.config['RAG_READY'] = ready
    return rag, ready


def reindex_all():
    """
    Rebuild the cloud AND local vector stores from the docs folder, then
    reload the active mode. Returns a list of error messages (empty if OK).
    Must be called with rag_lock held.
    """
    errors = []
    for mode, provider in MODE_TO_PROVIDER.items():
        print(f"🔄 Indexing for {mode} ({provider})...")
        rag = make_rag(provider)
        if not rag.build_vector_store(rebuild=True, silent=True):
            errors.append(f"Indexation {mode} échouée ({rag.last_error})")

    current = app.config.get('RAG_INSTANCE')
    provider = current.config.provider if current else CLOUD_PROVIDER
    rag, ready = activate(provider)
    if not ready:
        errors.append(f"Rechargement du mode actif échoué ({rag.last_error})")
    return errors


def current_mode():
    rag = app.config.get('RAG_INSTANCE')
    provider = rag.config.provider if rag else CLOUD_PROVIDER
    return 'local' if provider == LOCAL_PROVIDER else 'cloud'


# Initialize RAG integration - Defaulting to enabled
ENABLE_RAG = os.environ.get('ENABLE_RAG', '1') in ('1', 'true', 'True')
app.config['RAG_ENABLED'] = ENABLE_RAG
app.config['RAG_READY'] = False
app.config['RAG_INSTANCE'] = None
print(f"🔍 Checking RAG Integration (ENABLE_RAG={ENABLE_RAG})...")

if ENABLE_RAG:
    startup_provider = LOCAL_PROVIDER if _startup_provider == LOCAL_PROVIDER else CLOUD_PROVIDER
    try:
        rag, ready = activate(startup_provider)
        print(f"🔍 Provider: {rag.config.provider}")
        print(f"🔍 API Key Present: {'Yes' if rag.config.active_api_key else 'No'}")
        if ready:
            print('✅ RAG integration enabled and ready')
        else:
            print(f'⚠️ RAG integration enabled but initialization failed: {rag.last_error}')
    except Exception as e:
        print(f'❌ Failed to enable RAG integration: {e}')


def rag_disabled_response():
    return jsonify({"error": "RAG system not enabled"}), 503


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    if not app.config.get('RAG_ENABLED'):
        return rag_disabled_response()

    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Format de fichier non supporté"}), 400

    filename = secure_filename(file.filename)
    if not filename or not allowed_file(filename):
        return jsonify({"error": "Nom de fichier invalide"}), 400

    with rag_lock:
        docs_folder = get_docs_folder()
        os.makedirs(docs_folder, exist_ok=True)
        file.save(os.path.join(docs_folder, filename))

        try:
            print(f"🔄 Hybrid Indexing: {filename}")
            errors = reindex_all()
        except Exception as e:
            traceback.print_exc()
            return jsonify({"error": f"Erreur lors de l'indexation hybride : {e}"}), 500

    if errors:
        return jsonify({
            "message": "Fichier uploadé, mais l'indexation est incomplète",
            "filename": filename,
            "status": "partial",
            "warnings": errors,
        })
    return jsonify({
        "message": "Fichier uploadé et indexé pour tous les modes",
        "filename": filename,
        "status": "success",
    })


@app.route('/api/settings/mode', methods=['POST'])
def switch_mode():
    if not app.config.get('RAG_ENABLED'):
        return rag_disabled_response()

    data = request.get_json(silent=True) or {}
    mode = data.get('mode')  # 'cloud' or 'local'
    if mode not in MODE_TO_PROVIDER:
        return jsonify({"error": "Mode invalide"}), 400

    provider = MODE_TO_PROVIDER[mode]
    with rag_lock:
        try:
            rag, ready = activate(provider)
        except Exception as e:
            app.config['RAG_READY'] = False
            return jsonify({"error": f"Échec du passage en mode {mode}: {e}"}), 500

    if ready:
        print(f"🔄 Switched to {mode} mode ({provider})")
        return jsonify({"message": f"Passage en mode {mode} réussi", "provider": provider})
    return jsonify({
        "error": f"Échec de l'initialisation du mode {mode} ({rag.last_error}). "
                 "Vérifiez que les modèles sont téléchargés."
    }), 500


@app.route('/api/settings/mode', methods=['GET'])
def get_mode():
    return jsonify({"mode": current_mode(), "ready": bool(app.config.get('RAG_READY'))})


@app.route('/api/sources', methods=['GET'])
def list_sources():
    if not app.config.get('RAG_ENABLED'):
        return jsonify({"sources": []})

    docs_folder = get_docs_folder()
    if not os.path.exists(docs_folder):
        return jsonify({"sources": []})

    files = []
    for f in os.listdir(docs_folder):
        file_path = os.path.join(docs_folder, f)
        if allowed_file(f) and os.path.isfile(file_path):
            files.append({
                "name": f,
                "size": os.stat(file_path).st_size,
                "type": f.rsplit('.', 1)[1].lower(),
            })

    return jsonify({"sources": sorted(files, key=lambda x: x['name'])})


@app.route('/api/sources/delete', methods=['POST'])
def delete_source():
    if not app.config.get('RAG_ENABLED'):
        return rag_disabled_response()

    data = request.get_json(silent=True) or {}
    filename = data.get('filename')
    if not filename:
        return jsonify({"error": "Nom de fichier manquant"}), 400

    with rag_lock:
        file_path = os.path.join(get_docs_folder(), secure_filename(filename))
        if not os.path.isfile(file_path):
            return jsonify({"error": "Fichier non trouvé"}), 404

        try:
            os.remove(file_path)
            print(f"🗑️ Deleted source: {filename}")
            # Re-index BOTH stores so neither mode keeps the deleted document
            errors = reindex_all()
        except Exception as e:
            traceback.print_exc()
            return jsonify({"error": f"Erreur lors de la suppression : {e}"}), 500

    if errors:
        return jsonify({
            "message": "Source supprimée, mais la mise à jour de l'index est incomplète",
            "status": "partial",
            "warnings": errors,
        })
    return jsonify({"message": "Source supprimée et base mise à jour", "status": "success"})


@app.route('/api/health', methods=['GET'])
def health_check():
    status = {"internet": False, "local": False}

    # Check Cloud Connectivity (OpenRouter)
    try:
        response = requests.get("https://openrouter.ai/api/v1/models", timeout=2)
        status["internet"] = response.status_code == 200
    except requests.RequestException:
        pass

    # Check Local Connectivity (Ollama)
    try:
        base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1").rstrip('/')
        if base.endswith('/v1'):
            base = base[:-3]
        response = requests.get(f"{base}/api/tags", timeout=1)
        status["local"] = response.status_code == 200
    except requests.RequestException:
        pass

    return jsonify(status)


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()

    if not message:
        reply = "Please send a non-empty message."
    elif app.config.get('RAG_READY') and app.config.get('RAG_INSTANCE'):
        try:
            result = app.config['RAG_INSTANCE'].ask(message, return_context=False)
            if isinstance(result, dict):
                reply = result.get('answer') or "L'IA n'a pas pu générer de réponse. Réessayez."
            else:
                reply = str(result)
        except Exception as e:
            reply = f"RAG error: {e}"
    else:
        reply = ("Le système RAG n'est pas prêt. Vérifiez les logs du serveur "
                 "(clé API, modèles Ollama, documents).")

    return jsonify({"reply": reply, "timestamp": datetime.utcnow().isoformat() + 'Z'})


@app.errorhandler(413)
def file_too_large(_e):
    return jsonify({"error": "Fichier trop volumineux"}), 413


if __name__ == '__main__':
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5000))
    # Debug OFF by default: the Werkzeug debugger allows remote code execution
    debug = os.environ.get('FLASK_DEBUG', '0') in ('1', 'true', 'True')
    app.run(host=host, port=port, debug=debug)
