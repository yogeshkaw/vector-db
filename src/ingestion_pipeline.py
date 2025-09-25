import json
from typing import Dict, List, Any, Optional
from .config import Config
from .ai_client_factory import AIClientFactory
from .conversation_processor import ConversationProcessor
from .pinecone_client import PineconeClient

class ConversationIngestionPipeline:
    def __init__(self, config: Config):
        self.config = config
        self.ai_client = AIClientFactory.create_client(config)
        self.processor = ConversationProcessor()
        self.pinecone_client = PineconeClient(config)

    def setup_index(self, dimension: int = None) -> bool:
        """Initialize Pinecone index with appropriate dimension for the AI provider."""
        if dimension is None:
            dimension = self.config.get_embedding_dimension()
        return self.pinecone_client.create_index(dimension=dimension)

    def process_single_conversation(self, conversation_json: Dict[str, Any]) -> Optional[List[str]]:
        """Process a single conversation and return vector IDs."""
        try:
            print("Extracting conversation text...")
            conversation_text = self.processor.extract_conversation_text(conversation_json)

            if not conversation_text.strip():
                print("No conversation text found")
                return None

            print("Analyzing conversation with LLM...")
            extracted_info = self.ai_client.extract_conversation_info(conversation_text)

            if "error" in extracted_info:
                print(f"LLM analysis failed: {extracted_info['error']}")
                # Continue with basic processing
                extracted_info = {"summary": conversation_text[:200] + "..."}

            print("Creating metadata...")
            metadata = self.processor.create_metadata(conversation_json, extracted_info)

            print("Preparing documents for indexing...")
            documents = self.processor.prepare_documents_for_indexing(
                conversation_text, extracted_info, metadata
            )

            print(f"Generating embeddings for {len(documents)} documents...")
            texts = [doc['text'] for doc in documents]
            embeddings = self.ai_client.generate_embeddings(texts)

            print("Preparing vectors for Pinecone...")
            vectors = []
            for doc, embedding in zip(documents, embeddings):
                vector = {
                    "id": doc['id'],
                    "values": embedding,
                    "metadata": {
                        "text": doc['text'][:1000],  # Limit text in metadata
                        "type": doc['type'],
                        **doc['metadata']
                    }
                }
                vectors.append(vector)

            print("Uploading to Pinecone...")
            if self.pinecone_client.upsert_vectors(vectors):
                print(f"Successfully processed conversation with {len(vectors)} vectors")
                return [v['id'] for v in vectors]
            else:
                print("Failed to upload vectors to Pinecone")
                return None

        except Exception as e:
            print(f"Error processing conversation: {e}")
            return None

    def process_conversations_batch(self, conversations: List[Dict[str, Any]]) -> List[str]:
        """Process multiple conversations."""
        all_vector_ids = []

        for i, conversation in enumerate(conversations):
            print(f"\nProcessing conversation {i + 1}/{len(conversations)}")
            vector_ids = self.process_single_conversation(conversation)
            if vector_ids:
                all_vector_ids.extend(vector_ids)

        return all_vector_ids

    def ingest_from_file(self, file_path: str) -> List[str]:
        """Ingest conversations from a JSON file (supports both JSON and Python dict formats)."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read().strip()

            # Use the robust parsing method that handles both JSON and Python dict formats
            data = self.processor.parse_json_or_dict(file_content)

            if not data:
                print("Failed to parse file content")
                return []

            if isinstance(data, list):
                conversations = data
            elif isinstance(data, dict) and 'conversations' in data:
                conversations = data['conversations']
            else:
                conversations = [data]

            return self.process_conversations_batch(conversations)

        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return []

    def search_conversations(self, query: str, top_k: int = 5, filter: Optional[Dict] = None) -> List[Dict]:
        """Search for conversations using text query."""
        try:
            print(f"Searching for: {query}")
            query_embedding = self.ai_client.generate_embeddings([query])[0]
            results = self.pinecone_client.search(query_embedding, top_k=top_k, filter=filter)

            formatted_results = []
            for match in results:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "text": match.metadata.get('text', ''),
                    "type": match.metadata.get('type', ''),
                    "metadata": match.metadata
                })

            return formatted_results

        except Exception as e:
            print(f"Error searching conversations: {e}")
            return []

    def get_stats(self) -> Dict:
        """Get index statistics."""
        return self.pinecone_client.get_index_stats()

    def clear_index(self) -> bool:
        """Delete all vectors from the index."""
        print("🗑️  Clearing all vectors from the index...")
        return self.pinecone_client.delete_all_vectors()

    def delete_by_filter(self, filter_dict: Dict) -> bool:
        """Delete vectors matching the given filter."""
        print(f"🗑️  Deleting vectors with filter: {filter_dict}")
        return self.pinecone_client.delete_by_filter(filter_dict)

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete all vectors for a specific conversation."""
        print(f"🗑️  Deleting conversation: {conversation_id}")
        return self.pinecone_client.delete_by_filter({"conversation_id": conversation_id})