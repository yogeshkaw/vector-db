from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Any, Optional
import time
from .config import Config

class PineconeClient:
    def __init__(self, config: Config):
        self.config = config
        self.pc = Pinecone(api_key=config.pinecone_api_key)
        self.index_name = config.pinecone_index_name
        self.index = None

    def create_index(self, dimension: int = 1536, metric: str = "cosine") -> bool:
        """Create a Pinecone index if it doesn't exist."""
        try:
            # Check if index already exists
            existing_indexes = self.pc.list_indexes()
            if self.index_name in [index.name for index in existing_indexes]:
                print(f"Index '{self.index_name}' already exists")
                self.index = self.pc.Index(self.index_name)
                return True

            # Create new index
            self.pc.create_index(
                name=self.index_name,
                dimension=dimension,
                metric=metric,
                spec=ServerlessSpec(
                    cloud='aws',
                    region='us-east-1'
                )
            )

            # Wait for index to be ready
            while not self.pc.describe_index(self.index_name).status['ready']:
                time.sleep(1)

            self.index = self.pc.Index(self.index_name)
            print(f"Index '{self.index_name}' created successfully")
            return True

        except Exception as e:
            print(f"Error creating index: {e}")
            return False

    def connect_to_index(self) -> bool:
        """Connect to existing index."""
        try:
            self.index = self.pc.Index(self.index_name)
            # Test the connection by attempting to get stats
            # If API key is invalid, this will fail immediately
            stats = self.index.describe_index_stats()
            return True
        except Exception as e:
            print(f"Error connecting to index: {e}")
            self.index = None  # Clear the index on error
            return False

    def upsert_vectors(self, vectors: List[Dict[str, Any]]) -> bool:
        """Upload vectors to Pinecone index."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    return False

            # Batch upsert vectors
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i + batch_size]
                self.index.upsert(vectors=batch)

            print(f"Successfully upserted {len(vectors)} vectors")
            return True

        except Exception as e:
            print(f"Error upserting vectors: {e}")
            return False

    def search(self, query_vector: List[float], top_k: int = 5, filter: Optional[Dict] = None, max_retries: int = 3) -> List[Dict]:
        """Search for similar vectors with retry mechanism for eventual consistency."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    return []

            # Retry mechanism for eventual consistency
            for attempt in range(max_retries):
                results = self.index.query(
                    vector=query_vector,
                    top_k=top_k,
                    include_metadata=True,
                    filter=filter
                )

                # If we found results, return them
                if results.matches and len(results.matches) > 0:
                    return results.matches

                # If no results and we have retries left, wait and try again
                if attempt < max_retries - 1:
                    print(f"No results found, retrying in 5 seconds... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(5)

            return []

        except Exception as e:
            print(f"Error searching vectors: {e}")
            return []

    def delete_vectors(self, ids: List[str]) -> bool:
        """Delete vectors by IDs."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    return False

            self.index.delete(ids=ids)
            return True

        except Exception as e:
            print(f"Error deleting vectors: {e}")
            return False

    def delete_all_vectors(self) -> bool:
        """Delete all vectors from the index."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    return False

            # Delete all vectors in the default namespace
            self.index.delete(delete_all=True)
            print("✅ All vectors deleted successfully")
            return True

        except Exception as e:
            print(f"❌ Error deleting all vectors: {e}")
            return False

    def delete_by_filter(self, filter_dict: Dict[str, Any]) -> bool:
        """Delete vectors by metadata filter."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    return False

            self.index.delete(filter=filter_dict)
            print(f"✅ Vectors deleted with filter: {filter_dict}")
            return True

        except Exception as e:
            print(f"❌ Error deleting vectors with filter: {e}")
            return False

    def get_index_stats(self) -> Dict:
        """Get index statistics."""
        try:
            if not self.index:
                if not self.connect_to_index():
                    raise Exception("Failed to connect to index")

            stats = self.index.describe_index_stats()

            # Convert to dict format for easier handling
            return {
                'total_vector_count': stats.total_vector_count,
                'index_fullness': stats.index_fullness,
                'dimension': stats.dimension,
                'namespaces': dict(stats.namespaces) if stats.namespaces else {}
            }

        except Exception as e:
            print(f"Error getting index stats: {e}")
            raise  # Re-raise the exception instead of returning empty dict