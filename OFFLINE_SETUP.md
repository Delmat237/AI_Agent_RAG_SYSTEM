# Configuration du Mode Offline (Ollama) 🌐🚫

Ce guide vous explique comment faire fonctionner votre Assistant RAG sans connexion internet en utilisant **Ollama**.

## 1. Installation d'Ollama
1. Rendez-vous sur [ollama.com](https://ollama.com) et téléchargez la version correspondant à votre système (Linux, macOS ou Windows).
2. Suivez les instructions d'installation standard.

## 2. Téléchargement des Modèles
Ouvrez un terminal et exécutez les commandes suivantes pour télécharger les modèles recommandés :

```bash
# Modèle pour la discussion (Génération)
ollama pull llama3

# Modèle pour la recherche documentaire (Embeddings)
ollama pull nomic-embed-text
```

## 3. Configuration de l'Application
Modifiez votre fichier `.env` à la racine du projet pour activer le mode local :

```env
AI_PROVIDER=ollama
EMBEDDING_MODEL=nomic-embed-text
GENERATION_MODEL=llama3
OLLAMA_BASE_URL=http://localhost:11434/v1
```

## 4. Re-indexation (Optionnel)
Si vous aviez déjà des documents indexés avec OpenRouter (Cloud), vous devrez probablement reconstruire votre base de connaissance pour qu'elle soit compatible avec le modèle d'embedding local :

1. Supprimez le dossier `vector_store` (ou videz-le).
2. Relancez l'application. Elle reconstruira automatiquement la base en utilisant Ollama.

## Notes sur la Performance
- **Mémoire** : Il est recommandé d'avoir au moins 8 Go de RAM.
- **GPU** : Si vous avez une carte graphique NVIDIA, Ollama l'utilisera automatiquement pour des réponses beaucoup plus rapides.
