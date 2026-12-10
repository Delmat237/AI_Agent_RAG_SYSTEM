"""
Complete RAG System Setup and Management

This module provides utilities for managing the complete RAG system including:
- Vector store creation and updates
- Document management
- System diagnostics
- Performance monitoring

Author: ALD
Date: 2025
"""

import os
import sys
from typing import Optional, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from VectorStore_v2 import VectorStore
from rag_config import RAGConfig
from rag_application import RAGApplication


class RAGSystem:
    """
    Complete RAG system manager combining document processing and querying.
    """
    
    def __init__(self, config: Optional[RAGConfig] = None):
        """Initialize the RAG system."""
        self.config = config or RAGConfig.from_env()
        self.vector_store = None
        self.rag_app = None
        self.last_error: Optional[str] = None
    
    def build_vector_store(self, rebuild: bool = False, silent: bool = False) -> bool:
        """
        Build or rebuild the vector store.
        
        Args:
            rebuild (bool): Force rebuild even if store exists
            silent (bool): If True, bypass interactive prompts (for API use)
        
        Returns:
            bool: True if successful
        """
        store_path = self.config.vector_store_path
        
        # Check if already exists
        if os.path.exists(store_path) and not rebuild:
            if not silent:
                print(f"ℹ️  Vector store already exists at {store_path}")
                response = input("Rebuild? (y/n): ").strip().lower()
                if response != 'y':
                    return True
            else:
                # If silent and not forcing rebuild, just return if exists
                return True
        
        print("🔄 Building vector store...")
        
        try:
            # Initialize vector store builder with configured provider and model
            builder = VectorStore(
                api_key=self.config.active_api_key,
                base_url=self.config.api_base,
                model=self.config.embedding.model,
                chunk_size=self.config.chunking.chunk_size,
                chunk_overlap=self.config.chunking.chunk_overlap,
                batch_size=self.config.embedding.batch_size
            )
            
            # Build the store
            os.makedirs(self.config.docs_folder, exist_ok=True)
            builder.extract_save_vector_store(
                self.config.docs_folder,
                store_path
            )

            # The documents changed: every cached search result is stale
            # (for all providers, since they share the same documents).
            self.clear_query_cache()
            
            print("✅ Vector store built successfully")
            return True
        
        except Exception as e:
            self.last_error = f"{self.config.provider}: {e}"
            print(f"❌ Error building vector store: {e}")
            return False

    def clear_query_cache(self):
        """Delete the persisted query cache and the in-memory one."""
        cache_file = os.path.join(self.config.cache_dir, 'query_cache.json')
        if os.path.exists(cache_file):
            os.remove(cache_file)
        if self.rag_app:
            self.rag_app.query_cache = {}
    
    def initialize(self, rebuild: bool = False, silent: bool = True) -> bool:
        """
        Initialize the complete RAG system.
        
        Args:
            rebuild (bool): Rebuild vector store if it exists
            silent (bool): Pass through to build_vector_store
        
        Returns:
            bool: True if successful
        """
        print("🚀 Initializing RAG System...")
        self.last_error = None
        
        # Build vector store if needed
        if not os.path.exists(self.config.vector_store_path):
            if not self.build_vector_store(silent=silent):
                return False
        elif rebuild:
            if not self.build_vector_store(rebuild=True, silent=silent):
                return False
        
        # Initialize RAG application
        try:
            self.rag_app = RAGApplication(self.config)
        except Exception as e:
            self.rag_app = None
            self.last_error = f"{self.config.provider}: {e}"
            print(f"❌ Error initializing RAG application: {e}")
            return False
        
        # Load vector store
        if not self.rag_app.load_vector_store():
            self.last_error = f"{self.config.provider}: vector store could not be loaded"
            self.rag_app = None
            return False
        
        print("✅ RAG System initialized successfully!")
        return True
    
    def ask(self, query: str, **kwargs):
        """Ask a question to the RAG system."""
        if not self.rag_app:
            return {
                'answer': "System RAG non initialisé. Vérifiez si vos modèles sont prêts.",
                'sources': [],
                'metadata': {'status': 'not_initialized'}
            }
        
        return self.rag_app.ask(query, **kwargs)
    
    def interactive_session(self):
        """Start an interactive Q&A session."""
        if not self.rag_app:
            print("❌ RAG System not initialized.")
            return
        
        print("\n" + "="*60)
        print("🤖 RAG System - Interactive Mode")
        print("="*60)
        print("Type your questions below. Type 'exit' to quit.\n")
        
        while True:
            try:
                query = input("You: ").strip()
                
                if query.lower() == 'exit':
                    print("👋 Goodbye!")
                    break
                
                if not query:
                    continue
                
                print("\n🔍 Processing your question...\n")
                
                result = self.ask(query, return_context=False)
                
                print(f"Assistant: {result['answer']}\n")
                print(f"📚 Sources: {', '.join(result['sources'])}\n")
                print("-" * 60 + "\n")
            
            except KeyboardInterrupt:
                print("\n👋 Session ended.")
                break
            except Exception as e:
                print(f"❌ Error: {e}\n")
    
    def get_system_info(self) -> dict:
        """Get information about the RAG system."""
        if not self.rag_app:
            return {'status': 'Not initialized'}
        
        return {
            'status': 'Ready',
            'vector_store': self.rag_app.vector_store_stats,
            'config': {
                'docs_folder': self.config.docs_folder,
                'vector_store_path': self.config.vector_store_path,
                'cache_enabled': self.config.use_cache
            },
            'stats': self.rag_app.get_stats()
        }


def main():
    """Main entry point for the RAG system."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Complete RAG System Management'
    )
    parser.add_argument(
        'command',
        choices=['init', 'build', 'ask', 'interactive', 'info', 'reset-cache'],
        help='Command to execute'
    )
    parser.add_argument(
        '--query',
        type=str,
        help='Question to ask (for ask command)'
    )
    parser.add_argument(
        '--rebuild',
        action='store_true',
        help='Rebuild vector store'
    )
    parser.add_argument(
        '--context',
        action='store_true',
        help='Return context with answer'
    )
    
    args = parser.parse_args()
    
    # Initialize RAG system
    rag = RAGSystem()
    
    if args.command == 'init':
        rag.initialize(rebuild=args.rebuild)
    
    elif args.command == 'build':
        rag.build_vector_store(rebuild=True)
    
    elif args.command == 'ask':
        if not args.query:
            print("❌ Please provide a query with --query")
            sys.exit(1)
        rag.initialize()
        result = rag.ask(args.query, return_context=args.context)
        print("\n" + "="*60)
        print("Answer:", result['answer'])
        print("Sources:", ', '.join(result['sources']))
        if args.context and 'context' in result:
            print("\nContext Retrieved:")
            print(result['context'])
        print("="*60)
    
    elif args.command == 'interactive':
        rag.initialize()
        rag.interactive_session()
    
    elif args.command == 'info':
        rag.initialize()
        import json
        print(json.dumps(rag.get_system_info(), indent=2, ensure_ascii=False))
    
    elif args.command == 'reset-cache':
        rag.initialize()
        rag.rag_app.reset_cache()


if __name__ == '__main__':
    main()
