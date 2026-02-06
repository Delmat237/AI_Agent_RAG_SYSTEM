# AI Agent Workspace - RAG Hybride & Intelligent 🚀🤖

Une plateforme RAG (Retrieval-Augmented Generation) moderne, inspirée par **NotebookLM**, permettant une interaction fluide avec vos documents, que vous soyez connecté au Cloud ou totalement Hors-ligne.

## ✨ Nouvelles Fonctionnalités Phares

- **Interface Style NotebookLM** : Un espace de travail centré sur vos sources avec barre latérale de gestion et chat interactif.
- **Workspace Hybride** : Basculez instantanément entre le **Cloud** (OpenRouter) et le **Local** (Ollama).
- **Basculement Intelligent (Failover)** : Détection automatique de la connexion internet avec passage transparent en mode hors-ligne.
- **Support Multilingue Natif** : L'IA détecte et répond automatiquement dans la langue de votre question (Français, Anglais, etc.).
- **Gestion Dynamique des Sources** : Importez, listez et supprimez vos documents directement depuis l'interface web.

## 🏗️ Architecture du Système

```mermaid
graph TD
    User((Utilisateur))
    WebUI[Interface Workspace]
    App[Flask Backend]
    
    subgraph "Moteurs IA"
        OR[OpenRouter - Cloud]
        OL[Ollama - Local]
    end
    
    subgraph "Knowledge Base"
        CS[(Cloud Index)]
        LS[(Local Index)]
    end
    
    User <--> WebUI
    WebUI <--> App
    App -- Auto-Switch --- OR
    App -- Auto-Switch --- OL
    OR <--> CS
    OL <--> LS
```

## 🚀 Installation Rapide

### 1. Configuration Cloud
```bash
# Insta-setup des dépendances
bash setup.sh
# Configurez votre clé OpenRouter dans le .env
```

### 2. Configuration Offline (Ollama)
```bash
# Téléchargement automatique des modèles locaux (Llama3 & Nomic)
./setup_ollama.sh
```

### 3. Lancement
```bash
python chat_ui/app.py
# Accès via http://localhost:5000
```

## � Documentation Étendue

## 📚 Documentation Étendue

- **[Guide Setup Offline](documentation/OFFLINE_SETUP.md)** : Tout savoir sur le mode sans internet.
- **[Quick Start Guide](documentation/QUICKSTART.md)** : Commands CLI et premiers pas.
- **[Guide Complet (FR)](documentation/RAG_GUIDE_FR.md)** : Détails techniques et avancés.

## 🛠️ Composants Clés

- `chat_ui/` : Interface Web Workspace premium.
- `knowledge_base/` : Dossier contenant vos documents sources (PDF, Word, etc.).
- `rag_application.py` : Moteur hybride gérant la double indexation.
- `rag_config.py` : Gestionnaire de configuration dynamique.
- `setup_ollama.sh` : Automate de déploiement pour l'IA locale.

---

**Auteur**: AZANGUE LEONEL  
**Version**: 2.0 (Hybrid Edition)  
**License**: MIT 

