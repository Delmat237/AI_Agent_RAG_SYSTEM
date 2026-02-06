import os
import sys
from flask import Flask, render_template, request, jsonify
from datetime import datetime
from dotenv import load_dotenv

from werkzeug.utils import secure_filename

# Add parent directory to sys.path to allow importing from root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Load environment variables from .env file at the project root
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__, template_folder='templates', static_folder='static')

# Configuration for file uploads
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'xlsx', 'xls', 'json'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize RAG integration - Defaulting to enabled
ENABLE_RAG = os.environ.get('ENABLE_RAG', '1') in ('1', 'true', 'True')
print(f"🔍 Checking RAG Integration (ENABLE_RAG={ENABLE_RAG})...")

# ... (RAG initialization code) ...
# Actually I need to keep the initialization code here.

if ENABLE_RAG:
    try:
        from rag_system import RAGSystem
        rag = RAGSystem()
        
        print(f"🔍 Provider: {rag.config.provider}")
        print(f"🔍 API Key Present: {'Yes' if rag.config.active_api_key else 'No'}")
        
        # initialize may be heavy; attempt to initialize but don't crash the app on failure
        initialized = rag.initialize()
        app.config['RAG_ENABLED'] = True
        app.config['RAG_READY'] = bool(initialized)
        app.config['RAG_INSTANCE'] = rag
        
        if initialized:
            print('✅ RAG integration enabled and ready')
        else:
            print('⚠️ RAG integration enabled but initialization failed (Check vector store path)')
    except Exception as e:
        app.config['RAG_ENABLED'] = True
        app.config['RAG_READY'] = False
        app.config['RAG_INSTANCE'] = None
        print(f'❌ Failed to enable RAG integration: {e}')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if not app.config.get('RAG_ENABLED') or not app.config.get('RAG_INSTANCE'):
        return jsonify({"error": "RAG system not enabled"}), 500

    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        rag_instance = app.config['RAG_INSTANCE']
        upload_path = os.path.join(rag_instance.config.docs_folder, filename)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        file.save(upload_path)
        
        # Trigger DUAL re-indexing for Hybrid Mode
        try:
            print(f"🔄 Hybrid Indexing: {filename}")
            current_provider = rag_instance.config.provider
            
            # 1. Index for OpenRouter (Cloud)
            print("🚀 Indexing for Cloud...")
            os.environ['AI_PROVIDER'] = 'openrouter'
            rag_instance.config = rag_instance.config.from_env()
            rag_instance.initialize(rebuild=True)
            
            # 2. Index for Ollama (Local)
            print("🏠 Indexing for Local (Ollama)...")
            os.environ['AI_PROVIDER'] = 'ollama'
            rag_instance.config = rag_instance.config.from_env()
            try:
                rag_instance.initialize(rebuild=True)
            except Exception as e:
                print(f"⚠️ Local indexing failed (is Ollama running?): {e}")

            # Restore original provider
            os.environ['AI_PROVIDER'] = current_provider
            rag_instance.config = rag_instance.config.from_env()
            rag_instance.initialize()
            
            return jsonify({
                "message": "Fichier uploadé et indexé pour tous les modes",
                "filename": filename,
                "status": "success"
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"error": f"Erreur lors de l'indexation hybride : {str(e)}"}), 500
            
    return jsonify({"error": "Format de fichier non supporté"}), 400

@app.route('/api/settings/mode', methods=['POST'])
def switch_mode():
    data = request.get_json() or {}
    mode = data.get('mode') # 'cloud' or 'local'
    
    if mode not in ['cloud', 'local']:
        return jsonify({"error": "Mode invalide"}), 400
        
    provider = 'openrouter' if mode == 'cloud' else 'ollama'
    os.environ['AI_PROVIDER'] = provider
    
    rag_instance = app.config['RAG_INSTANCE']
    try:
        # Reload config and re-initialize
        from rag_config import RAGConfig
        rag_instance.config = RAGConfig.from_env()
        success = rag_instance.initialize()
        app.config['RAG_READY'] = bool(success)
        
        if success:
            print(f"🔄 Switched to {mode} mode ({provider})")
            return jsonify({"message": f"Passage en mode {mode} réussi", "provider": provider})
        else:
            return jsonify({"error": f"Échec de l'initialisation du mode {mode}. Vérifiez que les modèles sont téléchargés."}), 500
    except Exception as e:
        app.config['RAG_READY'] = False
        return jsonify({"error": f"Échec du passage en mode {mode}: {str(e)}"}), 500

@app.route('/api/settings/mode', methods=['GET'])
def get_mode():
    rag_instance = app.config['RAG_INSTANCE']
    mode = 'local' if rag_instance.config.provider == 'ollama' else 'cloud'
    return jsonify({"mode": mode})

@app.route('/api/sources', methods=['GET'])
def list_sources():
    if not app.config.get('RAG_INSTANCE'):
        return jsonify({"sources": []})
    
    docs_folder = app.config['RAG_INSTANCE'].config.docs_folder
    if not os.path.exists(docs_folder):
        return jsonify({"sources": []})
    
    files = []
    for f in os.listdir(docs_folder):
        if allowed_file(f):
            file_path = os.path.join(docs_folder, f)
            stats = os.stat(file_path)
            files.append({
                "name": f,
                "size": stats.st_size,
                "type": f.rsplit('.', 1)[1].lower() if '.' in f else 'unknown'
            })
    
    return jsonify({"sources": sorted(files, key=lambda x: x['name'])})

@app.route('/api/sources/delete', methods=['POST'])
def delete_source():
    data = request.get_json() or {}
    filename = data.get('filename')
    
    if not filename:
        return jsonify({"error": "Nom de fichier manquant"}), 400
        
    rag_instance = app.config['RAG_INSTANCE']
    file_path = os.path.join(rag_instance.config.docs_folder, secure_filename(filename))
    
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"🗑️ Deleted source: {filename}")
            # Re-index
            rag_instance.initialize(rebuild=True)
            return jsonify({"message": "Source supprimée et base mise à jour", "status": "success"})
        except Exception as e:
            return jsonify({"error": f"Erreur lors de la suppression : {str(e)}"}), 500
    else:
        return jsonify({"error": "Fichier non trouvé"}), 404

@app.route('/api/health', methods=['GET'])
def health_check():
    import requests
    status = {
        "internet": False,
        "local": False
    }
    
    # Check Cloud Connectivity (OpenRouter)
    try:
        response = requests.get("https://openrouter.ai/api/v1/models", timeout=2)
        if response.status_code == 200:
            status["internet"] = True
    except:
        status["internet"] = False
        
    # Check Local Connectivity (Ollama)
    try:
        rag_instance = app.config.get('RAG_INSTANCE')
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1").replace('/v1', '/api/tags')
        response = requests.get(ollama_url, timeout=1)
        if response.status_code == 200:
            status["local"] = True
    except:
        status["local"] = False
        
    return jsonify(status)

@app.route('/api/chat', methods=['POST'])
# ...
def chat():
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    
    if not message:
        reply = "Please send a non-empty message."
    else:
        # Check if RAG is actually ready
        is_ready = app.config.get('RAG_READY', False)
        
        if is_ready:
            try:
                result = app.config['RAG_INSTANCE'].ask(message, return_context=False)
                if isinstance(result, dict):
                    reply = result.get('answer') or "L'IA n'a pas pu générer de réponse. Réessayez."
                else:
                    reply = str(result)
            except Exception as e:
                reply = f"RAG error: {e}"
        else:
            # Fallback to echo if RAG initialization failed
            reply = f"Echo: {message}\n\n(Note: Le système RAG n'est pas encore prêt. Vérifiez les logs du serveur.)"
            
    response = {"reply": reply, "timestamp": datetime.utcnow().isoformat() + 'Z'}
    return jsonify(response)

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') in ('1', 'true', 'True')
    app.run(host=host, port=port, debug=debug)
