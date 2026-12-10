"""
Check that the configured provider answers a chat completion.

Usage: python scripts/check_connectivity.py   (uses AI_PROVIDER from .env)
"""

import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, PROJECT_ROOT)
load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

from rag_config import RAGConfig  # noqa: E402


def check_connectivity():
    config = RAGConfig.from_env()
    print(f"🔍 Testing provider: {config.provider}")
    print(f"🔍 API Base: {config.api_base}")
    print(f"🔍 Model: {config.generation.model}")
    
    client = OpenAI(
        api_key=config.active_api_key,
        base_url=config.api_base
    )
    
    try:
        print("📡 Sending test request...")
        response = client.chat.completions.create(
            model=config.generation.model,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        print("✅ Connectivity test successful!")
        print(f"💬 Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Connectivity test failed: {e}")
        if "localhost" in str(config.api_base) or "127.0.0.1" in str(config.api_base):
            print("💡 Tip: It looks like you're using a local provider (Ollama). Is Ollama running?")
        else:
            print("💡 Tip: Check your internet connection or API key.")

if __name__ == "__main__":
    check_connectivity()
