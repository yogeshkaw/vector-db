#!/usr/bin/env python3
"""
Example usage of the Conversation Ingestion Pipeline
"""

import json
from pathlib import Path
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src import Config, ConversationIngestionPipeline

def main():
    print("🚀 Conversation Vector Database Example")
    print("=" * 50)

    # Initialize configuration
    config = Config()

    if not config.validate():
        print("❌ Please configure your environment variables first!")
        print("Missing fields:", config.get_missing_fields())
        print("Copy config/.env.example to config/.env and fill in your credentials")
        return

    # Initialize pipeline
    print("📋 Initializing pipeline...")
    pipeline = ConversationIngestionPipeline(config)

    # Setup index
    print("🔧 Setting up Pinecone index...")
    if not pipeline.setup_index():
        print("❌ Failed to setup index")
        return

    # Example 1: Create and ingest sample conversation
    print("\n📝 Example 1: Creating and ingesting a sample conversation")
    sample_conversation = {
        "id": "example_001",
        "messages": [
            {
                "speaker": "user",
                "content": "I'm looking for information about your AI services. Can you tell me about pricing?",
                "timestamp": "2024-01-15T15:00:00Z"
            },
            {
                "speaker": "bot",
                "content": "I'd be happy to help with AI services pricing! We offer three tiers: Starter at $29/month for basic AI features, Professional at $99/month with advanced capabilities, and Enterprise with custom pricing for large-scale deployments.",
                "timestamp": "2024-01-15T15:00:30Z"
            },
            {
                "speaker": "user",
                "content": "What's included in the Professional plan?",
                "timestamp": "2024-01-15T15:01:00Z"
            },
            {
                "speaker": "bot",
                "content": "The Professional plan includes: unlimited API calls up to 1M per month, advanced natural language processing, custom model fine-tuning, priority support, and access to our latest AI models. It's perfect for growing businesses.",
                "timestamp": "2024-01-15T15:01:30Z"
            }
        ]
    }

    # Ingest the conversation
    vector_ids = pipeline.process_single_conversation(sample_conversation)
    if vector_ids:
        print(f"✅ Successfully ingested conversation with {len(vector_ids)} vectors")
    else:
        print("❌ Failed to ingest conversation")
        return

    # Example 2: Search conversations
    print("\n🔍 Example 2: Searching conversations")

    search_queries = [
        "AI pricing information",
        "Professional plan features",
        "API limits",
        "custom model training"
    ]

    for query in search_queries:
        print(f"\n🔎 Searching for: '{query}'")
        results = pipeline.search_conversations(query, top_k=3)

        if results:
            for i, result in enumerate(results[:2], 1):  # Show top 2 results
                print(f"   {i}. Score: {result['score']:.4f} | Type: {result['type']}")
                print(f"      Text: {result['text'][:150]}...")
                if 'topics' in result['metadata']:
                    print(f"      Topics: {result['metadata']['topics']}")
        else:
            print("   No results found")

    # Example 3: Ingest from file
    print("\n📁 Example 3: Ingesting from sample file")
    sample_file = Path(__file__).parent / "sample_conversation.json"

    if sample_file.exists():
        vector_ids = pipeline.ingest_from_file(str(sample_file))
        print(f"✅ Ingested {len(vector_ids)} vectors from file")

        # Search the newly ingested conversations
        print("\n🔍 Searching newly ingested conversations:")
        results = pipeline.search_conversations("login problems", top_k=2)
        for i, result in enumerate(results, 1):
            print(f"   {i}. Score: {result['score']:.4f}")
            print(f"      Text: {result['text'][:100]}...")
    else:
        print(f"❌ Sample file not found: {sample_file}")

    # Example 4: Get statistics
    print("\n📊 Example 4: Index Statistics")
    stats = pipeline.get_stats()
    if stats:
        print("   Index Statistics:")
        for key, value in stats.items():
            print(f"   - {key}: {value}")
    else:
        print("   ❌ Could not retrieve statistics")

    print("\n🎉 Example completed successfully!")
    print("\nNext steps:")
    print("1. Try running: python main.py --action search --query 'your search query'")
    print("2. Create your own conversation JSON files and ingest them")
    print("3. Experiment with different search queries and filters")

if __name__ == "__main__":
    main()