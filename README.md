# AI Agent Workspace — RAG hybride Cloud / Local

Plateforme RAG (Retrieval-Augmented Generation) inspirée de **NotebookLM** : posez des questions à vos documents (PDF, Word, Excel, texte) depuis une interface web, en ligne via **OpenRouter** ou hors-ligne via **Ollama**.

Le système maintient un index par mode et bascule automatiquement en local quand la connexion Internet est perdue, puis revient au cloud quand elle est rétablie.

## Fonctionnalités

- **Espace de travail web** : gestion des sources (import, liste, suppression) et chat.
- **Mode hybride** : OpenRouter (ou OpenAI) en cloud, Ollama en local, avec un index vectoriel dédié à chaque mode.
- **Bascule automatique** : surveillance de la connectivité et passage transparent cloud ⇄ local.
- **Réponses sourcées** : l'IA répond uniquement à partir des documents, dans la langue de la question.
- **Cache de requêtes** : invalidé automatiquement à chaque réindexation.

## Architecture

```mermaid
graph TD
    User((Utilisateur)) <--> WebUI[Interface web]
    WebUI <--> App[Backend Flask]

    subgraph Moteurs IA
        OR[OpenRouter - Cloud]
        OL[Ollama - Local]
    end

    subgraph Index vectoriels
        CS[(cloud_store.json)]
        LS[(local_store.json)]
    end

    App -- mode cloud --> OR
    App -- mode local --> OL
    OR <--> CS
    OL <--> LS
```

## Installation

Prérequis : Python 3.10+, et [Ollama](https://ollama.com) pour le mode hors-ligne.

```bash
bash scripts/setup.sh            # venv, dépendances, .env, dossiers
# Renseignez OPENROUTER_API_KEY (ou OPENAI_API_KEY) dans .env
bash scripts/setup_ollama.sh     # optionnel : modèles locaux (llama3, nomic-embed-text)
```

Placez vos documents dans `knowledge_base/` ou importez-les depuis l'interface.

## Lancement

```bash
source venv/bin/activate
python chat_ui/app.py            # http://localhost:5000
```

Avec Docker (Ollama tourne sur la machine hôte) :

```bash
docker compose up --build
```

En ligne de commande :

```bash
python rag_system.py init
python rag_system.py ask --query "Quel est le sujet principal ?"
python rag_system.py interactive
```

## Configuration

Toutes les variables sont documentées dans [`env.example`](env.example). Les principales :

| Variable | Rôle | Défaut |
|---|---|---|
| `AI_PROVIDER` | Mode au démarrage : `openrouter`, `openai` ou `ollama` | `openrouter` |
| `OPENROUTER_API_KEY` / `OPENAI_API_KEY` | Clé du fournisseur cloud | — |
| `OLLAMA_BASE_URL` | URL du serveur Ollama | `http://localhost:11434/v1` |
| `DOCS_FOLDER` | Dossier des documents | `./knowledge_base` |
| `HOST` / `PORT` | Adresse d'écoute du serveur web | `127.0.0.1` / `5000` |
| `FLASK_DEBUG` | Mode debug (ne jamais activer sur un réseau) | `0` |

> L'interface n'a pas d'authentification : ne l'exposez pas (`HOST=0.0.0.0`) sur un réseau non maîtrisé.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Les tests unitaires tournent hors-ligne. Pour vérifier les vrais services :

```bash
python scripts/check_connectivity.py   # fournisseur défini par AI_PROVIDER
python scripts/check_openrouter.py     # embeddings + génération OpenRouter
```

## Structure du projet

```
├── chat_ui/              # Application Flask (routes, templates, JS/CSS)
├── rag_application.py    # Recherche vectorielle, cache, génération
├── rag_system.py         # Construction de l'index, initialisation, CLI
├── rag_config.py         # Configuration par fournisseur
├── VectorStore_v2.py     # Chargement, découpage et embedding des documents
├── knowledge_base/       # Documents sources (non versionnés)
├── docs/                 # Guides détaillés
├── notebooks/            # Notebooks de démonstration
├── scripts/              # Installation et diagnostics
└── tests/                # Tests unitaires
```

## Documentation

- [Démarrage rapide](docs/QUICKSTART.md)
- [Mode hors-ligne](docs/OFFLINE_SETUP.md)
- [Guide complet (FR)](docs/RAG_GUIDE_FR.md)

## Licence

[MIT](LICENSE) — © 2026 AZANGUE LEONEL
