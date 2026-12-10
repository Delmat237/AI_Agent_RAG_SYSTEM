"""
RAG Configuration Module

Centralized configuration for the complete RAG system.
Manages all settings for vector store creation, querying, and AI responses.

Author: ALD
Date: 2026
"""

import os
from dataclasses import dataclass
from typing import Optional

# Racine du projet : les chemins relatifs sont résolus depuis ici,
# quel que soit le dossier courant au lancement.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def resolve_path(path: str) -> str:
    """Rend un chemin absolu, relatif à la racine du projet."""
    if os.path.isabs(path):
        return path
    return os.path.normpath(os.path.join(PROJECT_ROOT, path))


def _env_flag(*names: str, default: bool = True) -> bool:
    """Lit le premier booléen défini parmi plusieurs variables d'environnement."""
    for name in names:
        value = os.getenv(name)
        if value is not None:
            return value.strip().lower() in ("1", "true", "yes", "on")
    return default


@dataclass
class EmbeddingConfig:
    """Configuration for embedding generation."""
    model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    batch_size: int = 16
    dimension: int = 1536  # For text-embedding-3-small


@dataclass
class ChunkingConfig:
    """Configuration for document chunking."""
    chunk_size: int = 1000  # tokens
    chunk_overlap: int = 200  # tokens
    encoding: str = "cl100k_base"  # For GPT models


@dataclass
class SearchConfig:
    """Configuration for similarity search."""
    top_k: int = 5
    similarity_threshold: float = 0.3
    min_chunk_length: int = 50  # Minimum characters


@dataclass
class GenerationConfig:
    """Configuration for response generation."""
    model: str = os.getenv("GENERATION_MODEL", "gpt-4o-mini")
    temperature: float = 0.2  # bas pour des réponses factuelles
    max_tokens: int = 2000
    top_p: float = 0.9


@dataclass
class RAGConfig:
    """Complete RAG system configuration."""
    
    # API Keys
    openai_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    
    # API Provider Details
    provider: str = "openai"  # "openai" or "openrouter"
    api_base: Optional[str] = None
    
    # Paths
    docs_folder: str = "./knowledge_base"
    vector_store_path: str = "./vectorstore/vector_store.json"
    cache_dir: str = "./cache"
    
    # Sub-configurations
    embedding: EmbeddingConfig = None
    chunking: ChunkingConfig = None
    search: SearchConfig = None
    generation: GenerationConfig = None
    
    # System behavior
    use_cache: bool = True
    verbose: bool = True
    
    def __post_init__(self):
        """Initialize sub-configurations if not provided."""
        if self.embedding is None:
            self.embedding = EmbeddingConfig()
        if self.chunking is None:
            self.chunking = ChunkingConfig()
        if self.search is None:
            self.search = SearchConfig()
        if self.generation is None:
            self.generation = GenerationConfig()
        
        # Load API keys from environment if not provided
        if not self.openai_api_key:
            self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.openrouter_api_key:
            self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
            
        # Set default API bases
        if self.api_base is None:
            if self.provider == "openrouter":
                self.api_base = "https://openrouter.ai/api/v1"
            elif self.provider == "ollama":
                self.api_base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            else: # openai
                self.api_base = "https://api.openai.com/v1"
        
        # Resolve relative paths against the project root
        self.docs_folder = resolve_path(self.docs_folder)
        self.vector_store_path = resolve_path(self.vector_store_path)
        self.cache_dir = resolve_path(self.cache_dir)

        # Set provider-specific vector store paths to avoid model mismatch
        store_dir = os.path.dirname(self.vector_store_path)
        if self.provider == "ollama":
            self.vector_store_path = os.path.join(store_dir, "local_store.json")
        else:
            self.vector_store_path = os.path.join(store_dir, "cloud_store.json")

    @property
    def active_api_key(self) -> str:
        """Get the API key for the current provider."""
        if self.provider == "openrouter":
            return self.openrouter_api_key or ""
        elif self.provider == "ollama":
            return "ollama"  # Dummy key for Ollama, as it doesn't require one
        return self.openai_api_key or ""
    
    @classmethod
    def from_env(cls, provider: Optional[str] = None):
        """
        Create configuration from environment variables.

        Args:
            provider: Force a provider ("openai", "openrouter", "ollama")
                instead of reading AI_PROVIDER. Avoids mutating os.environ.
        """
        provider = (provider or os.getenv("AI_PROVIDER", "openai")).lower()

        # Model/base overrides are provider-specific so that cloud settings
        # never leak into the local (Ollama) index and vice versa.
        if provider == "ollama":
            api_base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            embed_model = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
            gen_model = os.getenv("OLLAMA_GENERATION_MODEL", "llama3")
        elif provider == "openrouter":
            api_base = os.getenv("API_BASE", "https://openrouter.ai/api/v1")
            embed_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
            gen_model = os.getenv("GENERATION_MODEL", "meta-llama/llama-3.1-8b-instruct:free")
        else:  # openai
            api_base = os.getenv("API_BASE", "https://api.openai.com/v1")
            embed_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
            gen_model = os.getenv("GENERATION_MODEL", "gpt-4o-mini")

        return cls(
            provider=provider,
            api_base=api_base,
            embedding=EmbeddingConfig(model=embed_model),
            generation=GenerationConfig(model=gen_model),
            docs_folder=os.getenv("DOCS_FOLDER", "./knowledge_base"),
            vector_store_path=os.getenv("VECTOR_STORE_PATH", "./vectorstore/vector_store.json"),
            cache_dir=os.getenv("CACHE_DIR", "./cache"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
            use_cache=_env_flag("ENABLE_CACHE", "USE_CACHE"),
            verbose=_env_flag("VERBOSE"),
        )

    def validate(self) -> bool:
        """Validate that all required keys are set."""
        if not self.active_api_key:
            raise ValueError(f"API key for provider '{self.provider}' is required")
        if not os.path.exists(self.docs_folder):
            raise ValueError(f"Docs folder not found: {self.docs_folder}")
        return True
