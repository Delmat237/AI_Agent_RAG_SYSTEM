# 🚀 Complete RAG System - Documentation

## Vue d'ensemble

Ce projet fournit un **système RAG (Retrieval-Augmented Generation) complet et prêt pour la production** qui combine:

1. **Retrieval (Récupération)**: Recherche de documents pertinents dans votre base de connaissances
2. **Augmentation**: Enrichissement du contexte avec les documents récupérés
3. **Generation (Génération)**: Création de réponses précises basées sur le contexte

## 🎯 Caractéristiques principales

### Traitement des documents
- ✅ Support de **plusieurs formats**: PDF, DOCX, Excel (XLSX/XLS), TXT, JSON
- ✅ **Extraction intelligente** de contenu avec préservation des métadonnées
- ✅ **Gestion des tables** et structures complexes

### Vectorisation et recherche
- ✅ **Embeddings OpenAI** (text-embedding-3-small)
- ✅ **Chunking intelligent** basé sur les tokens avec chevauchement
- ✅ **Recherche par similarité cosinus** précise
- ✅ **Expansion de requête** pour meilleurs résultats

### Performance et optimisation
- ✅ **Cache des requêtes** pour accélération
- ✅ **Traitement par batch** des documents
- ✅ **Gestion efficace** des ressources
- ✅ **Diagnostics du système** et métriques

### Production-ready
- ✅ **Gestion complète des erreurs**
- ✅ **Logging et diagnostics**
- ✅ **Interface CLI** pour utilisation facile
- ✅ **Configuration centralisée**
- ✅ **Support du traitement batch**

## 📁 Structure du projet

```
AI_Agent_RAG_SYSTEM/
├── rag_config.py                 # Configuration centralisée
├── rag_application.py            # Recherche et génération
├── rag_system.py                 # Gestionnaire du système + CLI
├── VectorStore_v2.py             # Création du store vectoriel
├── chat_ui/                      # Interface web Flask
├── knowledge_base/               # Vos documents (non versionnés)
├── vectorstore/                  # Index cloud_store.json / local_store.json
├── cache/                        # Cache des requêtes
├── notebooks/                    # Notebooks de démonstration
├── scripts/                      # Installation et diagnostics
├── tests/                        # Tests unitaires
├── requirements.txt              # Dépendances
└── env.example                   # Variables d'environnement
```

## 🚀 Démarrage rapide

### 1. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 2. Configuration

Créez un fichier `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENROUTER_API_KEY=your_openrouter_key_here (optionnel)
```

### 3. Initialisation du système

#### Option A: Via CLI

```bash
# Initialiser le système (construit le store vectoriel si nécessaire)
python rag_system.py init

# Interactif Q&A
python rag_system.py interactive

# Poser une question unique
python rag_system.py ask --query "Quel est le sujet principal?"

# Obtenir les infos du système
python rag_system.py info

# Réinitialiser le cache
python rag_system.py reset-cache
```

#### Option B: Via Python

```python
from rag_system import RAGSystem

# Créer et initialiser
rag = RAGSystem()
rag.initialize()

# Poser une question
result = rag.ask("Votre question ici?", return_context=True)
print(result['answer'])
print(result['sources'])
```

#### Option C: Via Notebook

Ouvrez `notebooks/RAG_Complete_System.ipynb` et exécutez les cellules séquentiellement.

## 📚 Guide d'utilisation avancée

### Configuration personnalisée

```python
from rag_config import RAGConfig, SearchConfig, GenerationConfig
from rag_application import RAGApplication

# Configuration personnalisée
config = RAGConfig()
config.search.top_k = 10  # Plus de résultats
config.search.similarity_threshold = 0.2  # Seuil plus bas
config.generation.temperature = 0.5  # Réponses plus déterministes

# Utiliser avec RAGApplication
rag = RAGApplication(config)
rag.load_vector_store()
result = rag.ask("Votre question?")
```

### Expansion de requête

Pour améliorer les résultats en générant des variantes de votre question:

```python
result = rag_app.ask(
    query="Quels sont les objectifs?",
    use_expansion=True,  # Génère des variantes
    top_k=5
)
```

### Traitement batch

Traiter plusieurs questions efficacement:

```python
queries = [
    "Question 1?",
    "Question 2?",
    "Question 3?"
]

results = rag_app.batch_ask(queries, return_context=True)

for query, result in zip(queries, results):
    print(f"Q: {query}")
    print(f"A: {result['answer']}")
    print(f"Sources: {result['sources']}\n")
```

### Recherche directe (sans génération)

Voir les documents récupérés avant génération:

```python
search_results = rag_app.search("Votre terme de recherche", top_k=3)

for score, text, metadata in search_results:
    print(f"Score: {score:.2%}")
    print(f"Source: {metadata.get('source')}")
    print(f"Contenu: {text[:200]}...\n")
```

### Prompts personnalisés

```python
custom_prompt = """You are a French expert assistant. Answer in French.
Be concise and factual. If information is not in the documents, say so."""

result = rag_app.ask(
    query="Votre question?",
    system_prompt=custom_prompt,
    return_context=True
)
```

### Gestion du cache

```python
# Afficher les stats du cache
print(f"Requêtes en cache: {len(rag_app.query_cache)}")

# Réinitialiser le cache
rag_app.reset_cache()

# Désactiver le cache
config.use_cache = False
```

## 🔧 Configuration détaillée

### Classes de configuration

#### EmbeddingConfig
```python
EmbeddingConfig(
    model: str = "text-embedding-3-small",  # Modèle OpenAI
    batch_size: int = 16,                    # Taille du batch
    dimension: int = 1536                    # Dimension des embeddings
)
```

#### ChunkingConfig
```python
ChunkingConfig(
    chunk_size: int = 1000,         # Tokens par chunk
    chunk_overlap: int = 200,       # Chevauchement entre chunks
    encoding: str = "cl100k_base"   # Encodage pour GPT
)
```

#### SearchConfig
```python
SearchConfig(
    top_k: int = 5,                        # Nombre de résultats
    similarity_threshold: float = 0.3,     # Seuil de pertinence
    min_chunk_length: int = 50             # Longueur minimale
)
```

#### GenerationConfig
```python
GenerationConfig(
    model: str = "gpt-4o-mini",     # Modèle GPT utilisé
    temperature: float = 0.7,        # Créativité (0=déterministe, 1=créatif)
    max_tokens: int = 2000,          # Tokens max dans réponse
    top_p: float = 0.9               # Nucleus sampling
)
```

## 📊 Monitoring et diagnostics

### Obtenir les statistiques du système

```python
stats = rag_app.get_stats()
# Retourne:
# - Infos du vector store (chunks, sources)
# - Taille du cache
# - Configuration utilisée
```

### Examiner les infos du système

```python
info = rag.get_system_info()
print(json.dumps(info, indent=2))
```

### Logs verbeux

```python
config.verbose = True  # Affiche les détails d'exécution
```

## 🔄 Reconstruire le store vectoriel

Si vous ajoutez des documents:

```bash
# Via CLI
python rag_system.py build --rebuild

# Via Python
rag = RAGSystem()
rag.build_vector_store(rebuild=True)
```

### Processus de construction

1. 📄 Charge tous les documents du dossier `knowledge_base/`
2. 🧩 Divise chaque document en chunks (avec chevauchement)
3. 🔗 Crée les embeddings pour chaque chunk
4. 💾 Sauvegarde le store en JSON

## ⚙️ Intégration avec vos applications

### Dans une application web (Flask/FastAPI)

```python
from fastapi import FastAPI
from rag_system import RAGSystem

app = FastAPI()
rag = RAGSystem()
rag.initialize()

@app.post("/ask")
async def ask_question(query: str):
    result = rag.ask(query, return_context=True)
    return {
        "answer": result['answer'],
        "sources": result['sources'],
        "confidence": result['metadata']['num_results']
    }
```

### Comme module importable

```python
from rag_application import RAGApplication
from rag_config import RAGConfig

# Dans votre code
config = RAGConfig()
rag = RAGApplication(config)
rag.load_vector_store()

# Utiliser
response = rag.ask("Votre question?")
```

## 🐛 Dépannage

### Problème: "Vector store not loaded"
```python
# Solution
rag.load_vector_store()  # ou spécifier le chemin
rag.load_vector_store("./vectorstore/vector_store.json")
```

### Problème: Résultats peu pertinents
```python
# Solutions
# 1. Augmenter top_k
rag.ask(query, top_k=10)

# 2. Baisser le seuil de similarité
config.search.similarity_threshold = 0.2

# 3. Utiliser l'expansion de requête
rag.ask(query, use_expansion=True)

# 4. Vérifier les documents récupérés
search_results = rag.search(query)
```

### Problème: Lenteur des requêtes
```python
# Solutions
# 1. Activer le cache
config.use_cache = True

# 2. Réduire top_k
config.search.top_k = 3

# 3. Vérifier la taille du vector store
stats = rag.get_stats()
```

## 📈 Optimisation de performance

### Tuning du chunk size

```python
# Pour plus de contexte par chunk
config.chunking.chunk_size = 1500

# Pour chunks plus petits et plus granulaires
config.chunking.chunk_size = 500
```

### Tuning du batch size

```python
# Pour traitement plus rapide (risque de rate limiting)
config.embedding.batch_size = 32

# Pour éviter les rate limits
config.embedding.batch_size = 8
```

### Optimisation du modèle d'embedding

```python
# text-embedding-3-small (défaut, moins cher, plus rapide)
# text-embedding-3-large (plus précis, plus lent)
config.embedding.model = "text-embedding-3-small"
```

## 🔐 Sécurité

- ✅ Ne commettez jamais vos clés API dans le repo
- ✅ Utilisez des variables d'environnement via `.env`
- ✅ Limitez les accès aux fichiers de cache
- ✅ Validez les entrées utilisateur pour les prompts personnalisés

## 📝 Exemple complet d'utilisation

```python
from rag_system import RAGSystem
from rag_config import RAGConfig, SearchConfig

# 1. Configuration
config = RAGConfig()
config.search = SearchConfig(top_k=5, similarity_threshold=0.3)

# 2. Initialisation
rag = RAGSystem(config)
rag.initialize(rebuild=False)

# 3. Questions uniques
q1 = rag.ask("Qu'est-ce que c'est?", return_context=False)
print(q1['answer'])

# 4. Questions multiples
queries = ["Q1?", "Q2?", "Q3?"]
results = rag.rag_app.batch_ask(queries)

# 5. Avec recherche directe
docs = rag.rag_app.search("terme", top_k=3)
for score, text, meta in docs:
    print(f"Pertinence: {score:.2%} - {meta['source']}")

# 6. Mode interactif
rag.interactive_session()
```

## 📚 Ressources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [RAG Concepts](https://docs.llamaindex.ai/concepts/rag/)
- [Vector Embeddings](https://platform.openai.com/docs/guides/embeddings)

## 📞 Support

Pour toute question ou problème:
1. Consultez la section "Dépannage"
2. Vérifiez vos clés API et variables d'environnement
3. Assurez-vous que les documents sont dans le dossier `knowledge_base/`
4. Consultez les logs (activez `verbose=True`)

## 🎓 Prochaines étapes

1. ✅ Ajouter vos propres documents
2. ✅ Customiser la configuration
3. ✅ Intégrer dans vos applications
4. ✅ Monitorer les performances
5. ✅ Ajuster les paramètres selon vos besoins

---

**Bon courage avec votre système RAG! 🚀**
