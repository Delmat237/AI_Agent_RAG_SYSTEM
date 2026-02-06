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
    temperature: float = 0.7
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
    def from_env(cls):
        """Create configuration from environment variables."""
        provider = os.getenv("AI_PROVIDER", "openai").lower()
        
        # Determine defaults based on provider
        if provider == "ollama":
            default_base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
            default_embed = "nomic-embed-text"
            default_gen = "llama3"
        elif provider == "openrouter":
            default_base = "https://openrouter.ai/api/v1"
            default_embed = "text-embedding-3-small"
            default_gen = "meta-llama/llama-3.1-8b-instruct:free"
        else: # openai
            default_base = "https://api.openai.com/v1"
            default_embed = "text-embedding-3-small"
            default_gen = "gpt-4o-mini"

        # Explicit overrides from env
        api_base = os.getenv("API_BASE", default_base)
        embed_model = os.getenv("EMBEDDING_MODEL", default_embed)
        gen_model = os.getenv("GENERATION_MODEL", default_gen)

        return cls(
            provider=provider,
            api_base=api_base,
            embedding=EmbeddingConfig(model=embed_model),
            generation=GenerationConfig(model=gen_model),
            docs_folder=os.getenv("DOCS_FOLDER", "./docs"),
            vector_store_path=os.getenv("VECTOR_STORE_PATH", "./vectorstore/vector_store.json"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
            use_cache=os.getenv("ENABLE_CACHE", "1") == "1"
        )
    
    def validate(self) -> bool:
        """Validate that all required keys are set."""
        if not self.active_api_key:
            raise ValueError(f"API key for provider '{self.provider}' is required")
        if not os.path.exists(self.docs_folder):
            raise ValueError(f"Docs folder not found: {self.docs_folder}")
        return True
