#!/usr/bin/env bash
set -euo pipefail

# Setup Ollama for RAG System
# This script pulls the necessary models for offline mode

echo "🐳 Checking if Ollama is running..."
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "❌ Error: Ollama is not running. Please start Ollama and try again."
    echo "💡 Tip: You can download it from https://ollama.com"
    exit 1
fi

echo "✅ Ollama is active!"

echo "📥 Pulling Embedding Model (nomic-embed-text)..."
ollama pull nomic-embed-text

echo "📥 Pulling Generation Model (llama3)..."
ollama pull llama3

echo "✨ All models are ready for offline mode!"
echo "🚀 Local mode is available (or set AI_PROVIDER=ollama in .env to start in local mode)"
