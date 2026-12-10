"""
Check OpenRouter embeddings and chat completion with the key from .env.

Usage: python scripts/check_openrouter.py
"""

import os
import sys

from dotenv import load_dotenv

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, PROJECT_ROOT)
load_dotenv(os.path.join(PROJECT_ROOT, '.env'))

from rag_config import RAGConfig  # noqa: E402
from rag_application import RAGApplication  # noqa: E402


def check_openrouter():
    print("Testing OpenRouter Integration...")
    
    # 1. Manually configure for OpenRouter
    # Note: We use openai/text-embedding-3-small as the model name for OpenRouter
    config = RAGConfig(
        provider="openrouter",
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
        verbose=True
    )
    
    # Override models for OpenRouter testing
    config.embedding.model = "openai/text-embedding-3-small"
    config.generation.model = "google/gemini-2.0-flash-001" 
    
    print(f"Provider: {config.provider}")
    print(f"API Base: {config.api_base}")
    print(f"Embedding Model: {config.embedding.model}")
    print(f"Generation Model: {config.generation.model}")
    
    try:
        app = RAGApplication(config)
        
        # Test Embeddings
        print("\n--- Testing Embeddings ---")
        test_text = "Ceci est un test d'intégration OpenRouter."
        embedding = app.client.embeddings.create(
            model=config.embedding.model,
            input=[test_text]
        ).data[0].embedding
        print(f"✅ Embedding successful! Dimension: {len(embedding)}")
        
        # Test Completion
        print("\n--- Testing Completion ---")
        response = app.client.chat.completions.create(
            model=config.generation.model,
            messages=[{"role": "user", "content": "Dis 'Coucou' si tu reçois ce message."}],
            max_tokens=10
        )
        print(f"✅ Completion successful! Response: {response.choices[0].message.content.strip()}")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    check_openrouter()
