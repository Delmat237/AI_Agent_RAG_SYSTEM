# Chat UI (Flask)

Quick local chat UI scaffold. This provides a minimal Flask backend plus a static frontend.

Install and run:

```bash
python -m pip install -r requirements.txt
python chat_ui/app.py
```

Open http://localhost:5000 in your browser.

Notes:
- The backend `/api/chat` currently echoes incoming messages. Replace the handler in `chat_ui/app.py` with your model or API call.
- Static assets are in `chat_ui/static` and template in `chat_ui/templates`.
