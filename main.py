#!/usr/bin/env python3
"""
Conversation Ingestion Pipeline for Pinecone Vector Database

This script ingests conversational data from JSON files into a Pinecone vector database
using Azure OpenAI for text processing and embedding generation.
"""

import argparse
import json
import sys
from pathlib import Path
from src import Config, ConversationIngestionPipeline

def main():
    parser = argparse.ArgumentParser(description='Ingest conversations into Pinecone vector database')
    parser.add_argument('--action', choices=['ingest', 'search', 'stats', 'clear', 'delete'], required=True,
                       help='Action to perform')
    parser.add_argument('--file', type=str, help='JSON file containing conversations')
    parser.add_argument('--query', type=str, help='Search query')
    parser.add_argument('--top-k', type=int, default=5, help='Number of results to return (default: 5)')
    parser.add_argument('--setup', action='store_true', help='Setup/create Pinecone index')
    parser.add_argument('--conversation-id', type=str, help='Conversation ID to delete')
    parser.add_argument('--filter', type=str, help='JSON filter for deletion (e.g., \'{"type":"topic"}\')')
    parser.add_argument('--confirm', action='store_true', help='Confirm deletion without prompt')

    args = parser.parse_args()

    # Load configuration
    config = Config()

    if not config.validate():
        missing = config.get_missing_fields()
        print(f"❌ Missing required configuration fields: {', '.join(missing)}")
        print("Please set these environment variables or create a .env file in the config/ directory")
        sys.exit(1)

    print("✅ Configuration validated successfully")

    # Initialize pipeline
    pipeline = ConversationIngestionPipeline(config)

    # Setup index if requested
    if args.setup or args.action == 'ingest':
        print("\n🔧 Setting up Pinecone index...")
        if not pipeline.setup_index():
            print("❌ Failed to setup Pinecone index")
            sys.exit(1)
        print("✅ Pinecone index ready")

    # Perform requested action
    if args.action == 'ingest':
        if not args.file:
            print("❌ --file argument required for ingestion")
            sys.exit(1)

        file_path = Path(args.file)
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            sys.exit(1)

        print(f"\n📥 Ingesting conversations from {file_path}")
        vector_ids = pipeline.ingest_from_file(str(file_path))

        if vector_ids:
            print(f"✅ Successfully ingested {len(vector_ids)} documents")
            print(f"Vector IDs: {vector_ids[:5]}{'...' if len(vector_ids) > 5 else ''}")
        else:
            print("❌ No documents were ingested")

    elif args.action == 'search':
        if not args.query:
            print("❌ --query argument required for search")
            sys.exit(1)

        print(f"\n🔍 Searching for: '{args.query}'")
        results = pipeline.search_conversations(args.query, top_k=args.top_k)

        if results:
            print(f"📋 Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. Score: {result['score']:.4f} | Type: {result['type']}")
                print(f"   Text: {result['text'][:200]}{'...' if len(result['text']) > 200 else ''}")
                if 'topics' in result['metadata']:
                    print(f"   Topics: {result['metadata']['topics']}")
        else:
            print("❌ No results found")

    elif args.action == 'stats':
        print("\n📊 Index Statistics:")
        stats = pipeline.get_stats()
        if stats and isinstance(stats, dict):
            for key, value in stats.items():
                print(f"   {key}: {value}")
        else:
            print("❌ Could not retrieve statistics")

    elif args.action == 'clear':
        print("\n🗑️  Clear All Vectors")
        if not args.confirm:
            stats = pipeline.get_stats()
            vector_count = stats.get('total_vector_count', 0) if stats else 'unknown'
            print(f"⚠️  This will delete ALL {vector_count} vectors from the index!")
            confirm = input("Are you sure? Type 'yes' to confirm: ")
            if confirm.lower() != 'yes':
                print("❌ Operation cancelled")
                sys.exit(0)

        if pipeline.clear_index():
            print("✅ All vectors deleted successfully")
        else:
            print("❌ Failed to delete vectors")

    elif args.action == 'delete':
        if args.conversation_id:
            print(f"\n🗑️  Deleting conversation: {args.conversation_id}")
            if not args.confirm:
                confirm = input("Are you sure? Type 'yes' to confirm: ")
                if confirm.lower() != 'yes':
                    print("❌ Operation cancelled")
                    sys.exit(0)

            if pipeline.delete_conversation(args.conversation_id):
                print("✅ Conversation deleted successfully")
            else:
                print("❌ Failed to delete conversation")

        elif args.filter:
            try:
                filter_dict = json.loads(args.filter)
                print(f"\n🗑️  Deleting vectors with filter: {filter_dict}")
                if not args.confirm:
                    confirm = input("Are you sure? Type 'yes' to confirm: ")
                    if confirm.lower() != 'yes':
                        print("❌ Operation cancelled")
                        sys.exit(0)

                if pipeline.delete_by_filter(filter_dict):
                    print("✅ Vectors deleted successfully")
                else:
                    print("❌ Failed to delete vectors")
            except json.JSONDecodeError:
                print("❌ Invalid JSON filter format")
                sys.exit(1)
        else:
            print("❌ --conversation-id or --filter argument required for deletion")
            sys.exit(1)

if __name__ == "__main__":
    main()