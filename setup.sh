#!/bin/bash
# Complete RAG System - Quick Setup Script
# This script will set up everything you need to get started

set -e  # Exit on error

echo "🚀 Complete RAG System - Setup Script"
echo "===================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
# Try python3 first, then python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    python_version=$(python3 --version 2>&1 | awk '{print $2}')
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    python_version=$(python --version 2>&1 | awk '{print $2}')
else
    echo "❌ Python not found! Please install Python 3.7 or higher"
    exit 1
fi
echo "   Found Python $python_version"
echo ""

# Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    echo "   ✅ Virtual environment created"
    echo "   To activate: source venv/bin/activate"
    echo ""
fi

# Install dependencies
echo "📚 Installing dependencies..."
$PYTHON_CMD -m pip install -r requirements.txt
echo "   ✅ Dependencies installed"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "   📝 .env file created"
    echo "   ⚠️  IMPORTANT: Edit .env and add your OPENAI_API_KEY"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p docs vectorstore cache
echo "   ✅ Directories created"
echo ""

# Check documents
echo "📄 Checking documents..."
doc_count=$(find docs -type f \( -name "*.pdf" -o -name "*.docx" -o -name "*.xlsx" -o -name "*.txt" \) 2>/dev/null | wc -l)
if [ "$doc_count" -gt 0 ]; then
    echo "   ✅ Found $doc_count document(s)"
else
    echo "   ℹ️  No documents found in docs/ folder"
    echo "   Place your PDF, DOCX, Excel, or TXT files in docs/"
fi
echo ""

# Build vector store
echo "🔨 Building vector store..."
if [ -f "vectorstore/vector_store.json" ]; then
    echo "   ℹ️  Vector store already exists"
    read -p "   Rebuild? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        $PYTHON_CMD rag_system.py build --rebuild
    fi
else
    echo "   Building new vector store..."
    $PYTHON_CMD rag_system.py init
fi
echo ""

# Final summary
echo "===================================="
echo "✅ Setup Complete!"
echo "===================================="
echo ""
echo "📚 Next Steps:"
echo ""
echo "1. 🎯 Interactive Q&A:"
echo "   $PYTHON_CMD rag_system.py interactive"
echo ""
echo "2. ❓ Ask a single question:"
echo "   $PYTHON_CMD rag_system.py ask --query \"Your question here?\""
echo ""
echo "3. 📊 View system information:"
echo "   $PYTHON_CMD rag_system.py info"
echo ""
echo "4. 📖 Open the Jupyter notebook:"
echo "   jupyter notebook RAG_Complete_System.ipynb"
echo ""
echo "5. 📚 Read the documentation:"
echo "   cat RAG_GUIDE_FR.md"
echo ""
echo "Happy questioning! 🚀"
