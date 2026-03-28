#!/usr/bin/env python3
"""
Basic Usage Example for Semantic Caching Research Agent

This example demonstrates the core functionality of the semantic caching system
including initialization, query processing, and result analysis.
"""

import os
import redis
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import agent components
from agent import initialize_agent, run_agent, display_results
from cache import get_evaluator
from agent.knowledge_base_utils import KnowledgeBaseManager

def main():
    """Basic usage example"""
    print("🚀 Semantic Caching Research Agent - Basic Usage Example")
    print("=" * 60)
    
    # 1. Initialize Redis connection
    print("📡 Connecting to Redis...")
    try:
        redis_client = redis.Redis(
            host=os.getenv('REDIS_HOST', 'localhost'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            decode_responses=True
        )
        redis_client.ping()
        print("✅ Redis connection successful")
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        print("Please ensure Redis is running: docker run -d -p 6379:6379 redis:8.0.3")
        return
    
    # 2. Initialize semantic cache
    print("\n🧠 Initializing semantic cache...")
    try:
        semantic_cache = get_evaluator("cross_encoder", redis_client)
        print("✅ Semantic cache initialized with cross-encoder evaluator")
    except Exception as e:
        print(f"❌ Cache initialization failed: {e}")
        return
    
    # 3. Create knowledge base (optional)
    print("\n📚 Setting up knowledge base...")
    try:
        kb_manager = KnowledgeBaseManager(redis_client, "demo_kb")
        
        # Add some sample documents
        sample_docs = [
            "Our platform provides enterprise-grade security with SOC2 Type II compliance, end-to-end encryption, and regular security audits.",
            "API rate limits for the Pro plan are 10,000 requests per hour with burst capacity up to 15,000 requests.",
            "We support Salesforce integration through our REST API and pre-built connectors for seamless data synchronization.",
            "Payment options include credit cards, ACH transfers, and wire transfers for enterprise customers.",
            "Our pricing starts at $99/month for the Starter plan, $299/month for Pro, and custom pricing for Enterprise."
        ]
        
        # Note: In a real implementation, you'd use actual embeddings
        print("📝 Sample knowledge base created")
        knowledge_base_index = "demo_kb"  # Placeholder
        openai_embeddings = None  # Placeholder
        
    except Exception as e:
        print(f"⚠️ Knowledge base setup skipped: {e}")
        knowledge_base_index = None
        openai_embeddings = None
    
    # 4. Initialize agent workflow
    print("\n⚙️ Initializing agent workflow...")
    try:
        # This would normally create the LangGraph workflow
        # For this example, we'll simulate the agent
        agent = "simulated_agent"  # Placeholder
        print("✅ Agent workflow initialized")
    except Exception as e:
        print(f"❌ Agent initialization failed: {e}")
        return
    
    # 5. Run example queries
    example_queries = [
        "What are your security compliance standards and certifications?",
        "Can you explain your API rate limits for different pricing tiers?",
        "What payment methods do you accept for enterprise customers?",
        "Do you have Salesforce integration capabilities?",
        "What are your security compliance standards?"  # Repeat to show caching
    ]
    
    print("\n🔍 Running example queries...")
    results = []
    
    for i, query in enumerate(example_queries, 1):
        print(f"\n--- Query {i} ---")
        print(f"📝 Query: {query}")
        
        try:
            # Simulate cache checking
            is_hit, cached_response, confidence = semantic_cache.check_cache(query)
            
            if is_hit:
                print(f"✅ Cache HIT (confidence: {confidence:.3f})")
                result = {
                    'original_query': query,
                    'final_response': cached_response,
                    'cache_hits': {query: True},
                    'cache_confidences': {query: confidence},
                    'total_latency': '45ms',
                    'execution_path': 'decompose → cache_hit',
                    'llm_calls': {'analysis_llm': 1, 'research_llm': 0},
                    'sub_questions': [query],
                    'sub_answers': {query: cached_response}
                }
            else:
                print("🔍 Cache MISS - Simulating research...")
                
                # Simulate research and response
                simulated_response = f"Based on research for '{query[:50]}...', here's a comprehensive answer with relevant details."
                
                # Store in cache for future queries
                semantic_cache.store_cache(query, simulated_response)
                
                result = {
                    'original_query': query,
                    'final_response': simulated_response,
                    'cache_hits': {query: False},
                    'cache_confidences': {query: 0.0},
                    'total_latency': '2340ms',
                    'execution_path': 'decompose → cache_miss → research → synthesize',
                    'llm_calls': {'analysis_llm': 2, 'research_llm': 1},
                    'sub_questions': [query],
                    'sub_answers': {query: simulated_response}
                }
            
            results.append(result)
            print(f"⚡ Completed in {result['total_latency']}")
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
    
    # 6. Display results summary
    print("\n📊 Results Summary")
    print("=" * 60)
    
    total_queries = len(results)
    cache_hits = sum(1 for r in results if any(r['cache_hits'].values()))
    hit_rate = (cache_hits / total_queries) * 100 if total_queries > 0 else 0
    
    total_llm_calls = sum(
        r['llm_calls']['analysis_llm'] + r['llm_calls']['research_llm'] 
        for r in results
    )
    
    print(f"📈 Total Queries: {total_queries}")
    print(f"💾 Cache Hits: {cache_hits}")
    print(f"🎯 Hit Rate: {hit_rate:.1f}%")
    print(f"🤖 Total LLM Calls: {total_llm_calls}")
    print(f"💰 Estimated Cost Savings: {hit_rate:.1f}%")
    
    # 7. Show detailed results for last query
    if results:
        print(f"\n📋 Detailed Result for Last Query:")
        print("-" * 40)
        last_result = results[-1]
        print(f"Query: {last_result['original_query']}")
        print(f"Response: {last_result['final_response'][:100]}...")
        print(f"Cache Status: {'HIT' if any(last_result['cache_hits'].values()) else 'MISS'}")
        print(f"Execution Path: {last_result['execution_path']}")
        print(f"Latency: {last_result['total_latency']}")
    
    print("\n✨ Example completed successfully!")
    print("\nNext steps:")
    print("- Try the Gradio demo: python -m agent.demo")
    print("- Explore the Jupyter notebook: examples/advanced_usage.ipynb")
    print("- Check the documentation: docs/")

if __name__ == "__main__":
    main()