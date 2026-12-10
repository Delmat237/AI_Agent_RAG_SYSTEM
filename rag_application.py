"""
Advanced RAG Application - Complete Production-Ready System

This module provides a comprehensive RAG (Retrieval-Augmented Generation) system
with advanced features including caching, reranking, and multi-query expansion.

Features:
- Advanced vector store management
- Intelligent document retrieval with reranking
- Multi-query expansion for better search
- Query caching for performance
- Support for multiple LLM providers
- Context window management
- Response quality metrics

Author: RAG System
Date: 2025
"""

import os
import json
import hashlib
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from openai import OpenAI
from rag_config import RAGConfig


class RAGApplication:
    """
    Advanced RAG Application for production use.
    
    Provides comprehensive functionality for:
    - Loading and querying vector stores
    - Multi-query expansion for better retrieval
    - Result reranking for improved relevance
    - Query caching for performance
    - Context-aware response generation
    - Streaming responses (optional)
    """
    
    def __init__(self, config: Optional[RAGConfig] = None):
        """
        Initialize the RAG application.
        
        Args:
            config (RAGConfig): Configuration object. Uses defaults if not provided.
        """
        self.config = config or RAGConfig.from_env()
        self.config.validate()
        
        # Initialize OpenAI client
        self.client = OpenAI(
            api_key=self.config.active_api_key,
            base_url=self.config.api_base
        )
        
        # Load vector store
        self.vector_store = None
        self.vector_store_stats = {}
        self._embedding_matrix = None  # (n_chunks, dim), lignes normalisées
        
        # Initialize cache
        self.query_cache = {}
        self._load_cache() if self.config.use_cache else None
        
        # System prompt template
        self.system_prompt_template = """You are an expert AI assistant specialized in answering questions based on provided documents.

Instructions:
1. Answer based ONLY on the provided context
2. If information is not in the context, respond appropriately in the user's language
3. Be precise, clear, and concise
4. Provide specific references to the documents when possible
5. If the question asks for information not in the documents, politely decline
6. CRITICAL: Always respond in the SAME LANGUAGE as the user's question (e.g., if asked in French, respond in French).

Format your answer in a clear, structured way with proper formatting."""
        
        if self.config.verbose:
            print("✅ RAG Application initialized successfully")
    
    def load_vector_store(self, path: Optional[str] = None) -> bool:
        """
        Load vector store from JSON file.
        
        Args:
            path (str): Path to vector store. Uses config default if not provided.
        
        Returns:
            bool: True if loaded successfully
        """
        path = path or self.config.vector_store_path
        
        if not os.path.exists(path):
            print(f"❌ Vector store not found at {path}")
            return False
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                self.vector_store = json.load(f)
            
            # Calculate statistics and the normalized embedding matrix
            self._compute_store_stats()
            self._build_embedding_matrix()
            
            if self.config.verbose:
                print(f"✅ Vector store loaded: {len(self.vector_store)} chunks")
                print(f"   Documents: {self.vector_store_stats.get('unique_sources', 0)}")
            
            return True
        except Exception as e:
            print(f"❌ Error loading vector store: {e}")
            return False
    
    def _build_embedding_matrix(self):
        """Pré-calcule la matrice d'embeddings normalisés pour une recherche vectorisée."""
        if not self.vector_store:
            self._embedding_matrix = None
            return
        matrix = np.asarray([item["embedding"] for item in self.vector_store], dtype=np.float32)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self._embedding_matrix = matrix / norms

    def _compute_store_stats(self):
        """Compute statistics about the vector store."""
        if not self.vector_store:
            return
        
        sources = set()
        total_tokens = 0
        
        for item in self.vector_store:
            sources.add(item.get('metadata', {}).get('source', 'unknown'))
            # Rough estimation: 1 token ≈ 4 characters
            total_tokens += len(item.get('text', '')) // 4
        
        self.vector_store_stats = {
            'total_chunks': len(self.vector_store),
            'unique_sources': len(sources),
            'estimated_tokens': total_tokens,
            'sources': list(sources)
        }
    
    def _generate_query_hash(self, query: str, top_k: int, use_expansion: bool = False) -> str:
        """
        Generate a hash for query caching.

        The key includes the provider and embedding model so that results
        computed against the cloud store are never served in local mode
        (and vice versa), plus every parameter that changes the results.
        """
        cache_key = "#".join([
            self.config.provider,
            self.config.embedding.model,
            query,
            str(top_k),
            str(self.config.search.similarity_threshold),
            "exp" if use_expansion else "noexp",
        ])
        return hashlib.md5(cache_key.encode()).hexdigest()
    
    def _load_cache(self):
        """Load cached queries from disk."""
        cache_file = os.path.join(self.config.cache_dir, 'query_cache.json')
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    self.query_cache = json.load(f)
            except (OSError, json.JSONDecodeError) as e:
                print(f"⚠️  Could not read cache, starting empty: {e}")
                self.query_cache = {}
    
    def _save_cache(self):
        """Save query cache to disk."""
        if not self.config.use_cache:
            return
        
        os.makedirs(self.config.cache_dir, exist_ok=True)
        cache_file = os.path.join(self.config.cache_dir, 'query_cache.json')
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.query_cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️  Could not save cache: {e}")
    
    @staticmethod
    def cosine_similarity(a: List[float], b: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        a, b = np.array(a), np.array(b)
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    
    def _expand_query(self, query: str, num_variations: int = 3) -> List[str]:
        """
        Generate multiple query variations for better retrieval.
        
        Args:
            query (str): Original query
            num_variations (int): Number of variations to generate
        
        Returns:
            List[str]: List of query variations
        """
        try:
            prompt = f"""Generate {num_variations} alternative ways to phrase this question, 
            focused on different aspects or keywords. Return only the questions, one per line.

Question: {query}"""
            
            response = self.client.chat.completions.create(
                model=self.config.generation.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=300
            )
            
            variations = response.choices[0].message.content.strip().split('\n')
            # Filter empty lines and limit to num_variations
            variations = [v.strip() for v in variations if v.strip()][:num_variations]
            
            return [query] + variations  # Include original query
        except Exception as e:
            if self.config.verbose:
                print(f"⚠️  Could not expand query: {e}")
            return [query]
    
    def search(self, query: str, top_k: Optional[int] = None, 
               use_expansion: bool = False) -> List[Tuple[float, str, Dict]]:
        """
        Search vector store for relevant documents.
        
        Args:
            query (str): Search query
            top_k (int): Number of results to return
            use_expansion (bool): Use query expansion for better results
        
        Returns:
            List of tuples: (similarity_score, text, metadata)
        """
        if self.vector_store is None:
            raise ValueError("Vector store not loaded")
        
        top_k = top_k or self.config.search.top_k

        # Empty knowledge base: nothing to search (and no API call needed)
        if self._embedding_matrix is None:
            return []
        
        # Check cache
        cache_key = self._generate_query_hash(query, top_k, use_expansion)
        if self.config.use_cache and cache_key in self.query_cache:
            return [tuple(r) for r in self.query_cache[cache_key]]
        
        # Prepare queries
        queries = self._expand_query(query) if use_expansion else [query]
        
        all_results = []
        
        for q in queries:
            # Get embedding for query
            query_emb = self.client.embeddings.create(
                model=self.config.embedding.model,
                input=[q]
            ).data[0].embedding
            
            # Compute all similarities at once (vectorized cosine)
            q = np.asarray(query_emb, dtype=np.float32)
            q_norm = np.linalg.norm(q)
            if q_norm == 0:
                continue
            if q.shape[0] != self._embedding_matrix.shape[1]:
                raise ValueError(
                    f"Embedding dimension mismatch: query={q.shape[0]}, "
                    f"store={self._embedding_matrix.shape[1]}. "
                    "Rebuild the vector store for this provider."
                )
            scores = self._embedding_matrix @ (q / q_norm)
            threshold = self.config.search.similarity_threshold
            for idx in np.nonzero(scores >= threshold)[0]:
                item = self.vector_store[idx]
                all_results.append((
                    float(scores[idx]),
                    item["text"],
                    item.get("metadata", {})
                ))
        
        # Deduplicate and sort by similarity
        seen = set()
        unique_results = []
        
        for score, text, metadata in sorted(all_results, key=lambda x: x[0], reverse=True):
            text_hash = hashlib.md5(text.encode()).hexdigest()
            if text_hash not in seen:
                seen.add(text_hash)
                unique_results.append((score, text, metadata))
        
        results = unique_results[:top_k]
        
        # Cache results
        if self.config.use_cache:
            self.query_cache[cache_key] = results
            self._save_cache()
        
        return results
    
    def ask(self, query: str, top_k: Optional[int] = None, 
            system_prompt: Optional[str] = None,
            use_expansion: bool = False,
            return_context: bool = False) -> Dict:
        """
        Ask a question and get AI-generated response based on knowledge base.
        
        Args:
            query (str): Question to ask
            top_k (int): Number of documents to retrieve
            system_prompt (str): Custom system prompt
            use_expansion (bool): Use query expansion
            return_context (bool): Include retrieved context in response
        
        Returns:
            Dict with keys:
            - answer: The AI response
            - context: Retrieved context (if return_context=True)
            - sources: List of source documents
            - metadata: Additional metadata
        """
        if self.vector_store is None:
            raise ValueError("Vector store not loaded. Call load_vector_store() first.")
        
        # Retrieve documents
        retrieved_docs = self.search(query, top_k=top_k, use_expansion=use_expansion)
        
        if not retrieved_docs:
            return {
                'answer': "No relevant information found in the knowledge base.",
                'context': "",
                'sources': [],
                'metadata': {'num_results': 0}
            }
        
        # Extract context and metadata
        context_parts = []
        sources = set()
        
        for score, text, metadata in retrieved_docs:
            source = metadata.get('source', 'Unknown')
            sources.add(source)
            context_parts.append(f"[{source}]\n{text}")
        
        context = "\n\n---\n\n".join(context_parts)
        
        # Build prompt: instructions + context in the system message,
        # the question alone in the user message (no duplicated instructions)
        system = system_prompt or self.system_prompt_template
        system_with_context = f"""{system}

## Knowledge Base Context:

{context}"""
        
        # Generate response
        try:
            response = self.client.chat.completions.create(
                model=self.config.generation.model,
                messages=[
                    {"role": "system", "content": system_with_context},
                    {"role": "user", "content": f"Question: {query}"}
                ],
                temperature=self.config.generation.temperature,
                max_tokens=self.config.generation.max_tokens,
                top_p=self.config.generation.top_p
            )
            
            answer = response.choices[0].message.content.strip()
        except Exception as e:
            answer = f"Error generating response: {e}"
        
        result = {
            'answer': answer,
            'sources': list(sources),
            'metadata': {
                'num_results': len(retrieved_docs),
                'timestamp': datetime.now().isoformat(),
                'query_expansion_used': use_expansion
            }
        }
        
        if return_context:
            result['context'] = context
            result['retrieved_docs'] = [
                {
                    'score': float(score),
                    'text': text,
                    'metadata': metadata
                }
                for score, text, metadata in retrieved_docs
            ]
        
        return result
    
    def batch_ask(self, queries: List[str], **kwargs) -> List[Dict]:
        """
        Ask multiple questions in batch.
        
        Args:
            queries (List[str]): List of questions
            **kwargs: Additional arguments passed to ask()
        
        Returns:
            List of response dictionaries
        """
        results = []
        for i, query in enumerate(queries, 1):
            if self.config.verbose:
                print(f"Processing query {i}/{len(queries)}...")
            try:
                result = self.ask(query, **kwargs)
                results.append(result)
            except Exception as e:
                results.append({'answer': f"Error: {e}"})
        
        return results
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store and RAG system."""
        return {
            'vector_store': self.vector_store_stats,
            'cache_size': len(self.query_cache),
            'config': {
                'top_k': self.config.search.top_k,
                'similarity_threshold': self.config.search.similarity_threshold,
                'generation_model': self.config.generation.model,
                'embedding_model': self.config.embedding.model
            }
        }
    
    def reset_cache(self):
        """Clear the query cache."""
        self.query_cache = {}
        cache_file = os.path.join(self.config.cache_dir, 'query_cache.json')
        if os.path.exists(cache_file):
            os.remove(cache_file)
        if self.config.verbose:
            print("✅ Cache cleared")
