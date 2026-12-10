# 🚀 Quick Start Guide - 5 Minutes to RAG

Get our complete RAG system running in 5 minutes!

## Step 1: Clone/Extract Files (30 seconds)

You already have the files. Just navigate to the project directory:

```bash
cd /path/to/AI_Agent_RAG_SYSTEM
```

## Step 2: Setup (2 minutes)

### Option A: Automated Setup (Recommended)
```bash
bash scripts/setup.sh
```

### Option B: Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Create config file
cp env.example .env

# Add your OpenAI API key to .env
# Edit .env with your favorite editor
```

## Step 3: Configuration (1 minute)

Edit `.env` file and add your API key:

```env
OPENAI_API_KEY=sk_your_actual_key_here
```

Get your key from: https://platform.openai.com/api-keys

## Step 4: Initialize System (1 minute)

```bash
python rag_system.py init
```

This will:
1. Load documents from `knowledge_base/` folder
2. Create embeddings
3. Save vector store

## Step 5: Start Asking Questions! (1 minute)

### Option 1: Interactive Mode (Recommended)
```bash
python rag_system.py interactive
```

Then type your questions. Type `exit` to quit.

### Option 2: Single Question
```bash
python rag_system.py ask --query "What is the main topic?"
```

### Option 3: Python Code
```python
from rag_system import RAGSystem

rag = RAGSystem()
rag.initialize()

result = rag.ask("Your question?")
print(result['answer'])
```

### Option 4: Jupyter Notebook
```bash
jupyter notebook notebooks/RAG_Complete_System.ipynb
```

## 📚 Common Commands

```bash
# Interactive Q&A
python rag_system.py interactive

# Ask one question
python rag_system.py ask --query "Your question?"

# Get system info
python rag_system.py info

# Rebuild vector store (after adding documents)
python rag_system.py build --rebuild

# Clear cache
python rag_system.py reset-cache
```

## 🎯 Your First Questions to Try

```
What is the main topic of the documents?
What are the key learning objectives?
What is the schedule?
Who are the instructors?
What materials are provided?
```

## ⚡ Pro Tips

### Tip 1: Better Results
Ask specific questions instead of vague ones:
- ✅ "What are the Python requirements?"
- ❌ "Tell me everything"

### Tip 2: Query with Context
See which documents are used:
```bash
python rag_system.py ask --query "Your question?" --context
```

### Tip 3: Add More Documents
1. Place PDF, DOCX, or TXT files in `knowledge_base/` folder
2. Run: `python rag_system.py build --rebuild`
3. Ask new questions!

### Tip 4: Custom Configuration
```python
from rag_config import RAGConfig

config = RAGConfig()
config.search.top_k = 10  # Get more results
config.generation.temperature = 0.5  # Less creative

rag = RAGSystem(config)
rag.initialize()
```

## 🔧 Troubleshooting

### Issue: "OpenAI API key not found"
**Solution:** Edit `.env` and add your actual API key

### Issue: "Vector store not found"
**Solution:** Run `python rag_system.py init`

### Issue: "No module named openai"
**Solution:** Run `pip install -r requirements.txt`

### Issue: Poor results
**Solutions:**
1. Try more specific questions
2. Ensure documents are in `knowledge_base/` folder
3. Rebuild vector store: `python rag_system.py build --rebuild`
4. Use query expansion: `rag.ask(query, use_expansion=True)`

## 📖 Next Steps

1. **Learn More**: Read [RAG_GUIDE_FR.md](RAG_GUIDE_FR.md) for complete documentation
2. **Explore Notebook**: Open [notebooks/RAG_Complete_System.ipynb](../notebooks/RAG_Complete_System.ipynb)
3. **Customize**: Adjust configuration for your needs
4. **Deploy**: Use the web UI, the CLI or Docker

## 💡 What Just Happened?

Your RAG system:
1. **Loaded** all documents from `knowledge_base/` folder
2. **Split** documents into manageable chunks
3. **Embedded** text using the configured provider
4. **Stored** embeddings in `vectorstore/cloud_store.json` (or `local_store.json` for Ollama)
5. **Enabled** similarity search and AI responses

## 🎓 Understanding RAG

RAG = Retrieval-Augmented Generation

```
Your Question
     ↓
[Vector Search] → Find Relevant Documents
     ↓
[Retrieve Context] → Get Document Text
     ↓
[Send to AI] → GPT-4o-mini Generates Answer
     ↓
Answer Based on Your Documents
```

## 🚀 Ready to Deploy?

### Web Application
Run `python chat_ui/app.py` and open http://localhost:5000 (see `chat_ui/app.py` for the Flask integration)

### Import as Module
```python
from rag_system import RAGSystem

rag = RAGSystem()
rag.initialize()
# Use in your application
```

### Batch Processing
```python
questions = ["Q1?", "Q2?", "Q3?"]
results = rag.rag_app.batch_ask(questions)
```

## 📞 Need Help?

1. Check `.env` is configured correctly
2. Verify documents are in `knowledge_base/` folder
3. Read error messages carefully
4. Check [RAG_GUIDE_FR.md](RAG_GUIDE_FR.md) for detailed help

---

## Summary

✅ Install dependencies: `pip install -r requirements.txt`  
✅ Configure API key: Edit `.env`  
✅ Initialize: `python rag_system.py init`  
✅ Start: `python rag_system.py interactive`  

**That's it! You now have a complete RAG system! 🎉**

For more information, see:
- [RAG_GUIDE_FR.md](RAG_GUIDE_FR.md) - Complete documentation in French
- [RAG_Complete_System.ipynb](../notebooks/RAG_Complete_System.ipynb) - Interactive notebook

**Happy questioning! 🚀**
