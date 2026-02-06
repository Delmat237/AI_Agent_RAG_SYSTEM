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
    model: str = "text-embedding-3-small"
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
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 0.9


@dataclass
class RAGConfig:
    """Complete RAG system configuration."""
    
    # API Keys
    openai_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    
    # Paths
    docs_folder: str = "./docs"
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
    
    @classmethod
    def from_env(cls):
        """Create configuration from environment variables."""
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
            docs_folder=os.getenv("DOCS_FOLDER", "./docs"),
            vector_store_path=os.getenv("VECTOR_STORE_PATH", "./vectorstore/vector_store.json"),
        )
    
    def validate(self) -> bool:
        """Validate that all required keys are set."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required")
        if not os.path.exists(self.docs_folder):
            raise ValueError(f"Docs folder not found: {self.docs_folder}")
        return True
