import os, requests
k = os.getenv("OPENAI_API_KEY")
r = requests.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {k}"}, timeout=10)
print(r.status_code, r.text)

