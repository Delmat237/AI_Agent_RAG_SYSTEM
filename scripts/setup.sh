#!/usr/bin/env bash
# Set up the project: virtual environment, dependencies, .env and folders.
# Usage: bash scripts/setup.sh
set -euo pipefail

cd "$(dirname "$0")/.."

echo "🚀 AI Agent RAG System - Setup"
echo "=============================="

# Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Python not found. Please install Python 3.10 or higher."
    exit 1
fi
echo "📋 Found $($PYTHON_CMD --version)"

# Virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment (venv/)..."
    $PYTHON_CMD -m venv venv
fi
# shellcheck disable=SC1091
source venv/bin/activate

echo "📚 Installing dependencies..."
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

# Environment file
if [ ! -f ".env" ]; then
    cp env.example .env
    echo "⚙️  .env created from env.example: add your OPENROUTER_API_KEY / OPENAI_API_KEY"
else
    echo "✅ .env already exists"
fi

# Folders
mkdir -p knowledge_base vectorstore cache

doc_count=$(find knowledge_base -type f \( -name "*.pdf" -o -name "*.docx" -o -name "*.xlsx" -o -name "*.xls" -o -name "*.txt" -o -name "*.json" \) | wc -l)
if [ "$doc_count" -gt 0 ]; then
    echo "📄 Found $doc_count document(s) in knowledge_base/"
else
    echo "📄 knowledge_base/ is empty: add documents there or upload them from the web UI"
fi

echo ""
echo "✅ Setup complete. Next steps:"
echo "   source venv/bin/activate"
echo "   bash scripts/setup_ollama.sh      # optional, for offline mode"
echo "   python chat_ui/app.py             # http://localhost:5000"
