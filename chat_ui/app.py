import os
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__, template_folder='templates', static_folder='static')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    # Optional: if RAG integration is enabled and initialized, use it
    if not message:
        reply = "Please send a non-empty message."
    else:
        if app.config.get('RAG_ENABLED') and app.config.get('RAG_READY'):
            try:
                result = app.config['RAG_INSTANCE'].ask(message, return_context=False)
                # RAGApplication.ask expected to return dict with 'answer'
                reply = result.get('answer') if isinstance(result, dict) else str(result)
            except Exception as e:
                reply = f"RAG error: {e}"
        else:
            reply = f"Echo: {message}"
    response = {"reply": reply, "timestamp": datetime.utcnow().isoformat() + 'Z'}
    return jsonify(response)


if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') in ('1', 'true', 'True')
    app.run(host=host, port=port, debug=debug)


# Initialize optional RAG integration at import time if requested
if os.environ.get('ENABLE_RAG', '0') in ('1', 'true', 'True'):
    try:
        from rag_system import RAGSystem
        rag = RAGSystem()
        # initialize may be heavy; attempt to initialize but don't crash the app on failure
        initialized = rag.initialize()
        app.config['RAG_ENABLED'] = True
        app.config['RAG_READY'] = bool(initialized)
        app.config['RAG_INSTANCE'] = rag
        if initialized:
            print('✅ RAG integration enabled and ready')
        else:
            print('⚠️ RAG integration enabled but initialization failed')
    except Exception as e:
        app.config['RAG_ENABLED'] = True
        app.config['RAG_READY'] = False
        app.config['RAG_INSTANCE'] = None
        print(f'❌ Failed to enable RAG integration: {e}')
