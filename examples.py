"""
RAG System - Usage Examples and Patterns

This file contains practical examples of how to use the complete RAG system.
Copy and adapt these examples for your own use cases.

Author: RAG System
Date: 2025
"""

# ============================================================================
# EXAMPLE 1: Basic Usage
# ============================================================================

def example_basic_usage():
    """Most simple usage pattern."""
    from rag_system import RAGSystem
    
    # Initialize
    rag = RAGSystem()
    rag.initialize()
    
    # Ask a question
    result = rag.ask("What is the main topic?")
    
    print("Answer:", result['answer'])
    print("Sources:", result['sources'])


# ============================================================================
# EXAMPLE 2: Using RAGApplication Directly
# ============================================================================

def example_rag_application():
    """Direct usage of RAGApplication for more control."""
    from rag_application import RAGApplication
    from rag_config import RAGConfig
    
    # Create config and app
    config = RAGConfig()
    rag = RAGApplication(config)
    rag.load_vector_store()
    
    # Ask with all options
    result = rag.ask(
        query="What are the main topics?",
        top_k=5,
        use_expansion=False,
        return_context=True
    )
    
    print("Answer:", result['answer'])
    print("Sources:", result['sources'])
    print("Context:", result['context'][:200], "...")


# ============================================================================
# EXAMPLE 3: Custom Configuration
# ============================================================================

def example_custom_config():
    """Using custom configuration for your use case."""
    from rag_config import RAGConfig, SearchConfig, GenerationConfig
    from rag_application import RAGApplication
    
    # Create custom config
    config = RAGConfig()
    
    # Adjust search parameters
    config.search = SearchConfig(
        top_k=10,                      # Retrieve 10 documents
        similarity_threshold=0.2,      # Lower threshold for more results
        min_chunk_length=50
    )
    
    # Adjust generation parameters
    config.generation = GenerationConfig(
        model="gpt-4o-mini",
        temperature=0.5,               # More deterministic
        max_tokens=3000
    )
    
    # Use it
    rag = RAGApplication(config)
    rag.load_vector_store()
    result = rag.ask("Your question?")
    
    return result


# ============================================================================
# EXAMPLE 4: Query Expansion for Better Results
# ============================================================================

def example_query_expansion():
    """Using query expansion to find better results."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # With query expansion (slower but better results)
    result = rag.ask(
        query="What are the requirements?",
        use_expansion=True,   # Generate query variations
        top_k=5,
        return_context=True
    )
    
    print(f"Found {result['metadata']['num_results']} documents")
    print("Query expansion was used:", result['metadata']['query_expansion_used'])
    return result


# ============================================================================
# EXAMPLE 5: Batch Processing Multiple Queries
# ============================================================================

def example_batch_processing():
    """Process multiple queries efficiently."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    questions = [
        "What is the course duration?",
        "Who are the instructors?",
        "What materials are provided?",
        "What is the schedule?"
    ]
    
    # Process all at once
    results = rag.batch_ask(questions, return_context=False)
    
    for query, result in zip(questions, results):
        print(f"\nQ: {query}")
        print(f"A: {result['answer'][:200]}...")
        print(f"Sources: {', '.join(result.get('sources', []))}")


# ============================================================================
# EXAMPLE 6: Direct Search Without Generation
# ============================================================================

def example_direct_search():
    """Search documents directly to see what will be retrieved."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # Search for relevant documents
    search_results = rag.search("machine learning AI", top_k=5)
    
    print(f"Found {len(search_results)} documents:\n")
    
    for i, (score, text, metadata) in enumerate(search_results, 1):
        print(f"--- Result {i} ---")
        print(f"Relevance Score: {score:.2%}")
        print(f"Source: {metadata.get('source', 'Unknown')}")
        print(f"Content preview: {text[:150]}...")
        print()


# ============================================================================
# EXAMPLE 7: Custom System Prompt
# ============================================================================

def example_custom_prompt():
    """Use a custom system prompt to control response style."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # French expert prompt
    french_prompt = """Tu es un expert français spécialisé en éducation.
Réponds toujours en français.
Sois précis, concis et factuel.
Si l'information n'est pas disponible, dis-le."""
    
    result = rag.ask(
        query="Quels sont les objectifs pédagogiques?",
        system_prompt=french_prompt,
        return_context=True
    )
    
    return result


# ============================================================================
# EXAMPLE 8: Cache Management
# ============================================================================

def example_cache_management():
    """Manage the query cache."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # First query - will be cached
    result1 = rag.ask("What is the main topic?")
    print(f"Cached queries: {len(rag.query_cache)}")
    
    # Same query again - will use cache (faster)
    result2 = rag.ask("What is the main topic?")
    
    # Get cache stats
    stats = rag.get_stats()
    print(f"Cache size: {stats['cache_size']}")
    
    # Clear cache if needed
    rag.reset_cache()
    print("Cache cleared")


# ============================================================================
# EXAMPLE 9: System Diagnostics
# ============================================================================

def example_diagnostics():
    """Get diagnostic information about the system."""
    import json
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # Get detailed statistics
    stats = rag.get_stats()
    
    print("Vector Store Statistics:")
    print(json.dumps(stats, indent=2, ensure_ascii=False))
    
    # Get store information
    print("\nVector Store Info:")
    for source in rag.vector_store_stats['sources']:
        print(f"  - {source}")
    
    print(f"\nTotal chunks: {rag.vector_store_stats['total_chunks']}")
    print(f"Unique documents: {rag.vector_store_stats['unique_sources']}")


# ============================================================================
# EXAMPLE 10: Building a New Vector Store
# ============================================================================

def example_rebuild_vector_store():
    """Rebuild the vector store (e.g., after adding new documents)."""
    from rag_system import RAGSystem
    
    rag = RAGSystem()
    
    # Build from scratch (will overwrite existing)
    success = rag.build_vector_store(rebuild=True)
    
    if success:
        print("Vector store built successfully!")
        info = rag.get_system_info()
        print(f"Total chunks: {info['vector_store']['total_chunks']}")


# ============================================================================
# EXAMPLE 11: Interactive Session
# ============================================================================

def example_interactive_session():
    """Start an interactive Q&A session."""
    from rag_system import RAGSystem
    
    rag = RAGSystem()
    rag.initialize()
    
    # Start interactive mode
    rag.interactive_session()


# ============================================================================
# EXAMPLE 12: Integration with Web Framework (Flask)
# ============================================================================

def example_flask_integration():
    """Example integration with Flask."""
    
    try:
        from flask import Flask, request, jsonify
        from rag_system import RAGSystem
        
        app = Flask(__name__)
        rag = RAGSystem()
        rag.initialize()
        
        @app.route('/ask', methods=['POST'])
        def ask_question():
            data = request.json
            query = data.get('query')
            
            if not query:
                return jsonify({'error': 'No query provided'}), 400
            
            result = rag.ask(query, return_context=True)
            
            return jsonify({
                'answer': result['answer'],
                'sources': result['sources'],
                'num_documents': result['metadata']['num_results']
            })
        
        @app.route('/search', methods=['GET'])
        def search():
            query = request.args.get('q')
            top_k = int(request.args.get('top_k', 5))
            
            results = rag.rag_app.search(query, top_k=top_k)
            
            return jsonify({
                'results': [
                    {
                        'score': float(score),
                        'text': text[:200],
                        'source': metadata.get('source')
                    }
                    for score, text, metadata in results
                ]
            })
        
        @app.route('/stats', methods=['GET'])
        def get_stats():
            info = rag.get_system_info()
            return jsonify(info)
        
        return app
    
    except ImportError:
        print("Flask not installed. Install with: pip install flask")


# ============================================================================
# EXAMPLE 13: Response Quality Metrics
# ============================================================================

def example_quality_metrics():
    """Calculate quality metrics for responses."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    result = rag.ask("Your question?", return_context=True)
    
    # Calculate metrics
    metrics = {
        'num_documents_retrieved': result['metadata']['num_results'],
        'sources': len(result['sources']),
        'answer_length': len(result['answer']),
        'timestamp': result['metadata']['timestamp']
    }
    
    if 'retrieved_docs' in result:
        avg_relevance = sum(doc['score'] for doc in result['retrieved_docs']) / len(result['retrieved_docs'])
        metrics['average_relevance'] = avg_relevance
    
    print("Response Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")
    
    return metrics


# ============================================================================
# EXAMPLE 14: Semantic Search
# ============================================================================

def example_semantic_search():
    """Use semantic search to find documents by meaning."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    # These queries should find similar documents
    similar_queries = [
        "What is the course about?",
        "Tell me about the program",
        "What is the subject?"
    ]
    
    print("Semantic Search Results:\n")
    
    for query in similar_queries:
        results = rag.search(query, top_k=1)
        if results:
            score, text, metadata = results[0]
            print(f"Query: {query}")
            print(f"Top match relevance: {score:.2%}")
            print(f"Source: {metadata.get('source')}\n")


# ============================================================================
# EXAMPLE 15: Conditional Response Generation
# ============================================================================

def example_conditional_generation():
    """Generate responses based on search results."""
    from rag_application import RAGApplication
    
    rag = RAGApplication()
    rag.load_vector_store()
    
    query = "Is this information in the documents?"
    search_results = rag.search(query, top_k=3)
    
    # Check relevance threshold
    if search_results and search_results[0][0] > 0.5:
        # Good results - generate response
        result = rag.ask(query, return_context=True)
        print("Confident response:")
        print(result['answer'])
    else:
        # Poor results - indicate uncertainty
        print("Not enough relevant information found in the knowledge base.")
        print("Please rephrase your question or check the documents.")


# ============================================================================
# Main - Run Examples
# ============================================================================

if __name__ == "__main__":
    import inspect
    
    # List all examples
    current_module = inspect.getmodule(inspect.currentframe())
    examples = [
        obj for name, obj in inspect.getmembers(current_module)
        if name.startswith('example_') and callable(obj)
    ]
    
    print("Available Examples:")
    print("=" * 60)
    
    for i, example in enumerate(examples, 1):
        doc = example.__doc__ or "No description"
        print(f"{i}. {example.__name__}")
        print(f"   {doc.strip()}\n")
    
    print("=" * 60)
    print("\nTo run an example:")
    print("  from examples import example_basic_usage")
    print("  example_basic_usage()")
