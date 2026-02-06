# AI Agent Demo - Agentic AI and RAG Implementation

This project demonstrates two key AI concepts through practical implementations:

1. **Agentic AI**: Direct interaction with Large Language Models (LLMs) via OpenRouter API
2. **RAG (Retrieval-Augmented Generation)**: Enhanced AI responses using document knowledge bases

## 🚀 Get Started

For a 5-minute setup and your first interaction, see the **[Quick Start Guide](QUICKSTART.md)**.

## 📚 Documentation

- **[Quick Start Guide](QUICKSTART.md)** - 5-minute setup and common commands.
- **[Complete French Guide](RAG_GUIDE_FR.md)** - Detailed explanation of features, configuration, and advanced usage.
- **[Interactive Workshop](RAG_Complete_System.ipynb)** - Jupyter notebook for step-by-step learning.

## 🏗️ Core Components

- `rag_system.py`: Main CLI tool and system manager.
- `rag_application.py`: Advanced RAG engine with caching and query expansion.
- `rag_config.py`: Centralized configuration management.
- `docs/`: Place your PDF, DOCX, or TXT documents here.

## 🛠️ Quick Commands

```bash
# Automated setup
bash setup.sh

# Initialize/Rebuild vector store
python rag_system.py init

# Start interactive chat
python rag_system.py interactive

# Ask a single question
python rag_system.py ask --query "What is the main topic?"
```

## 📋 Features

- **Advanced Retrieval**: Query expansion, similarity thresholds, and smart reranking.
- **Performance**: Query caching and batch processing.
- **Production Ready**: Structured logging, error handling, and CLI interface.
- **Multi-format Support**: PDF, Word, Excel, TXT, and JSON.

---

**Author**: AZANGUE LEONEL
**License**: MIT 

