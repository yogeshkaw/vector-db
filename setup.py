#!/usr/bin/env python3
"""
Setup script for Pinecone Vector Database
Initializes the index with proper schema and validates configuration
"""

import sys
import time
from typing import Dict, Any
from src import Config, PineconeClient, AIClientFactory

class VectorDatabaseSetup:
    def __init__(self):
        self.config = Config()
        self.pinecone_client = None
        self.ai_client = None

    def validate_configuration(self) -> bool:
        """Validate all required configuration is present."""
        print("🔍 Validating configuration...")

        if not self.config.validate():
            missing = self.config.get_missing_fields()
            print(f"❌ Missing required configuration fields:")
            for field in missing:
                print(f"   - {field}")
            print("\n💡 Please update your config/.env file with the required values")
            return False

        print("✅ Configuration validation successful")
        return True

    def test_ai_connection(self) -> bool:
        """Test connection to AI provider (Azure OpenAI or OpenAI)."""
        provider_name = "Azure OpenAI" if self.config.ai_provider == "azure" else "OpenAI"
        print(f"🔗 Testing {provider_name} connection...")

        try:
            self.ai_client = AIClientFactory.create_client(self.config)

            # Test with a simple embedding request
            test_text = ["Hello, this is a test message."]
            embeddings = self.ai_client.generate_embeddings(test_text)

            if embeddings and len(embeddings) == 1 and len(embeddings[0]) > 0:
                print(f"✅ {provider_name} connection successful")
                print(f"   Embedding dimension: {len(embeddings[0])}")
                return True
            else:
                print(f"❌ {provider_name} returned invalid embeddings")
                return False

        except Exception as e:
            print(f"❌ {provider_name} connection failed: {e}")
            return False

    def setup_pinecone_index(self) -> bool:
        """Setup Pinecone index with proper schema."""
        print("🗄️  Setting up Pinecone index...")

        try:
            self.pinecone_client = PineconeClient(self.config)

            # Get embedding dimension from AI provider
            if not self.ai_client:
                print("❌ AI client not initialized")
                return False

            # Test embedding to get dimension
            test_embeddings = self.ai_client.generate_embeddings(["test"])
            dimension = len(test_embeddings[0])

            print(f"📏 Using embedding dimension: {dimension}")

            # Create index
            if self.pinecone_client.create_index(dimension=dimension, metric="cosine"):
                print("✅ Pinecone index created successfully")

                # Wait a moment for index to be fully ready
                print("⏳ Waiting for index to be fully ready...")
                time.sleep(5)

                return True
            else:
                print("❌ Failed to create Pinecone index")
                return False

        except Exception as e:
            print(f"❌ Pinecone setup failed: {e}")
            return False

    def create_sample_vectors(self) -> bool:
        """Create sample vectors to test the setup."""
        print("📝 Creating sample vectors for testing...")

        try:
            # Sample conversation data
            sample_docs = [
                {
                    "id": "setup_test_1",
                    "text": "User: Hello, I need help with my account. Bot: I'd be happy to help you with your account. What specific issue are you experiencing?",
                    "type": "full_conversation",
                    "metadata": {
                        "timestamp": "2024-01-15T10:00:00Z",
                        "message_count": 2,
                        "has_bot": True,
                        "has_human": True,
                        "topics": ["account_help", "customer_support"],
                        "sentiment": "neutral",
                        "setup_test": True
                    }
                },
                {
                    "id": "setup_test_2",
                    "text": "Topic: Account Help - Customer requesting assistance with account-related issues",
                    "type": "topic",
                    "metadata": {
                        "timestamp": "2024-01-15T10:00:00Z",
                        "topic": "account_help",
                        "setup_test": True
                    }
                }
            ]

            # Generate embeddings
            texts = [doc["text"] for doc in sample_docs]
            embeddings = self.ai_client.generate_embeddings(texts)

            # Prepare vectors
            vectors = []
            for doc, embedding in zip(sample_docs, embeddings):
                vector = {
                    "id": doc["id"],
                    "values": embedding,
                    "metadata": {
                        "text": doc["text"][:1000],  # Truncate for metadata
                        "type": doc["type"],
                        **doc["metadata"]
                    }
                }
                vectors.append(vector)

            # Upload vectors
            if self.pinecone_client.upsert_vectors(vectors):
                print(f"✅ Successfully uploaded {len(vectors)} sample vectors")
                # Wait for vectors to be indexed (Pinecone consistency)
                print("⏳ Waiting for vectors to be indexed...")
                time.sleep(10)
                return True
            else:
                print("❌ Failed to upload sample vectors")
                return False

        except Exception as e:
            print(f"❌ Sample vector creation failed: {e}")
            return False

    def test_search_functionality(self) -> bool:
        """Test search functionality with sample data."""
        print("🔍 Testing search functionality...")

        try:
            # First check index stats to ensure vectors exist
            stats = self.pinecone_client.get_index_stats()
            vector_count = stats.get('total_vector_count', 0) if stats else 0
            print(f"📊 Index contains {vector_count} vectors")

            if vector_count == 0:
                print("❌ No vectors found in index - skipping search test")
                return False

            # Test search query
            query = "help with account issues"
            query_embedding = self.ai_client.generate_embeddings([query])[0]
            print(f"🎯 Search query: '{query}'")
            print(f"📐 Query embedding dimension: {len(query_embedding)}")

            results = self.pinecone_client.search(query_embedding, top_k=2)
            print(f"🔍 Raw search results: {len(results) if results else 0} matches")

            if results and len(results) > 0:
                print(f"✅ Search test successful - found {len(results)} results")
                for i, result in enumerate(results):
                    print(f"   {i+1}. Score: {result.score:.4f} | Type: {result.metadata.get('type', 'unknown')}")
                    print(f"       ID: {result.id}")
                return True
            else:
                print("❌ Search test failed - no results found")
                print("💡 This might be due to Pinecone indexing delay. Try running the search again in a few minutes.")
                return False

        except Exception as e:
            print(f"❌ Search test failed: {e}")
            return False

    def cleanup_test_data(self) -> bool:
        """Remove test vectors from the index."""
        print("🧹 Cleaning up test data...")

        try:
            test_ids = ["setup_test_1", "setup_test_2"]
            if self.pinecone_client.delete_vectors(test_ids):
                print("✅ Test data cleaned up successfully")
                return True
            else:
                print("❌ Failed to cleanup test data")
                return False

        except Exception as e:
            print(f"❌ Cleanup failed: {e}")
            return False

    def display_index_info(self):
        """Display information about the created index."""
        print("\n📊 Index Information:")

        try:
            stats = self.pinecone_client.get_index_stats()
            if stats:
                print(f"   Index Name: {self.config.pinecone_index_name}")
                print(f"   Total Vectors: {stats.get('total_vector_count', 0)}")
                print(f"   Index Fullness: {stats.get('index_fullness', 0)}")
                print(f"   Dimension: {stats.get('dimension', 'unknown')}")
            else:
                print("   Could not retrieve index statistics")

        except Exception as e:
            print(f"   Error retrieving stats: {e}")

    def run_full_setup(self, include_test_data: bool = True) -> bool:
        """Run the complete setup process."""
        print("🚀 Starting Vector Database Setup")
        print("=" * 50)

        # Step 1: Validate configuration
        if not self.validate_configuration():
            return False

        # Step 2: Test AI connection
        if not self.test_ai_connection():
            return False

        # Step 3: Setup Pinecone index
        if not self.setup_pinecone_index():
            return False

        if include_test_data:
            # Step 4: Create sample vectors
            if not self.create_sample_vectors():
                return False

            # Step 5: Test search functionality
            if not self.test_search_functionality():
                return False

            # Step 6: Cleanup test data
            if not self.cleanup_test_data():
                print("⚠️  Warning: Could not cleanup test data")

        # Step 7: Display final info
        self.display_index_info()

        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next Steps:")
        print("1. Run: python main.py --action ingest --file examples/sample_conversation.json")
        print("2. Run: python main.py --action search --query 'your search query'")
        print("3. Run: python main.py --action stats")

        return True

def main():
    """Main setup function."""
    import argparse

    parser = argparse.ArgumentParser(description='Setup Vector Database')
    parser.add_argument('--no-test-data', action='store_true',
                       help='Skip creating test data during setup')
    parser.add_argument('--validate-only', action='store_true',
                       help='Only validate configuration without setting up')

    args = parser.parse_args()

    setup = VectorDatabaseSetup()

    if args.validate_only:
        success = setup.validate_configuration()
        if success:
            print("✅ Configuration is valid")
        sys.exit(0 if success else 1)

    success = setup.run_full_setup(include_test_data=not args.no_test_data)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()