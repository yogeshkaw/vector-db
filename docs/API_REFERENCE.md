# API Reference

## Classes

### Config

Configuration management class that loads environment variables.

**Methods:**
- `validate() -> bool`: Validates that all required configuration fields are present
- `get_missing_fields() -> List[str]`: Returns list of missing configuration fields

**Properties:**
- `azure_openai_api_key`: Azure OpenAI API key
- `azure_openai_endpoint`: Azure OpenAI endpoint URL
- `azure_openai_deployment`: Azure OpenAI deployment name
- `azure_openai_version`: Azure OpenAI API version
- `pinecone_api_key`: Pinecone API key
- `pinecone_environment`: Pinecone environment
- `pinecone_index_name`: Pinecone index name

### AzureOpenAIClient

Client for interacting with Azure OpenAI services.

**Constructor:**
```python
AzureOpenAIClient(config: Config)
```

**Methods:**

#### `generate_embeddings(texts: List[str]) -> List[List[float]]`
Generate embeddings for a list of texts.

**Parameters:**
- `texts`: List of text strings to embed

**Returns:** List of embedding vectors

**Raises:** Exception on API errors

#### `extract_conversation_info(conversation_text: str) -> Dict[str, Any]`
Extract structured information from conversation using LLM.

**Parameters:**
- `conversation_text`: The conversation text to analyze

**Returns:** Dictionary containing:
- `topics`: List of main topics
- `questions`: Key questions asked
- `solutions`: Solutions provided
- `sentiment`: Conversation sentiment
- `entities`: Named entities found
- `summary`: Brief conversation summary

**Raises:** Exception on API errors

### ConversationProcessor

Processes JSON conversations and prepares them for indexing.

**Methods:**

#### `extract_conversation_text(conversation_json: Dict[str, Any]) -> str`
Convert JSON conversation to readable text format.

**Parameters:**
- `conversation_json`: JSON conversation data

**Returns:** Formatted conversation text

#### `create_metadata(conversation_json: Dict[str, Any], extracted_info: Dict[str, Any]) -> Dict[str, Any]`
Create metadata for the conversation.

**Parameters:**
- `conversation_json`: Original JSON data
- `extracted_info`: Information extracted by LLM

**Returns:** Metadata dictionary

#### `prepare_documents_for_indexing(conversation_text: str, extracted_info: Dict[str, Any], metadata: Dict[str, Any]) -> List[Dict[str, Any]]`
Prepare documents for vector indexing.

**Parameters:**
- `conversation_text`: Formatted conversation text
- `extracted_info`: LLM-extracted information
- `metadata`: Conversation metadata

**Returns:** List of document dictionaries ready for indexing

### PineconeClient

Client for interacting with Pinecone vector database.

**Constructor:**
```python
PineconeClient(config: Config)
```

**Methods:**

#### `create_index(dimension: int = 1536, metric: str = "cosine") -> bool`
Create a Pinecone index if it doesn't exist.

**Parameters:**
- `dimension`: Vector dimension (default: 1536)
- `metric`: Distance metric (default: "cosine")

**Returns:** True if successful, False otherwise

#### `connect_to_index() -> bool`
Connect to existing index.

**Returns:** True if successful, False otherwise

#### `upsert_vectors(vectors: List[Dict[str, Any]]) -> bool`
Upload vectors to Pinecone index.

**Parameters:**
- `vectors`: List of vector dictionaries with id, values, and metadata

**Returns:** True if successful, False otherwise

#### `search(query_vector: List[float], top_k: int = 5, filter: Optional[Dict] = None, max_retries: int = 3) -> List[Dict]`
Search for similar vectors with retry mechanism for eventual consistency.

**Parameters:**
- `query_vector`: Query embedding vector
- `top_k`: Number of results to return (default: 5)
- `filter`: Optional metadata filter
- `max_retries`: Maximum retry attempts for eventual consistency (default: 3)

**Returns:** List of search result matches

**Note:** The search method includes automatic retry logic to handle Pinecone's eventual consistency. If no results are found on the first attempt, it will retry with 5-second delays up to `max_retries` times.

#### `delete_vectors(ids: List[str]) -> bool`
Delete vectors by IDs.

**Parameters:**
- `ids`: List of vector IDs to delete

**Returns:** True if successful, False otherwise

#### `get_index_stats() -> Dict`
Get index statistics.

**Returns:** Dictionary with index statistics

### ConversationIngestionPipeline

Main orchestration class for the ingestion pipeline.

**Constructor:**
```python
ConversationIngestionPipeline(config: Config)
```

**Methods:**

#### `setup_index(dimension: int = 1536) -> bool`
Initialize Pinecone index.

**Parameters:**
- `dimension`: Vector dimension

**Returns:** True if successful, False otherwise

#### `process_single_conversation(conversation_json: Dict[str, Any]) -> Optional[List[str]]`
Process a single conversation and return vector IDs.

**Parameters:**
- `conversation_json`: JSON conversation data

**Returns:** List of vector IDs if successful, None otherwise

#### `process_conversations_batch(conversations: List[Dict[str, Any]]) -> List[str]`
Process multiple conversations.

**Parameters:**
- `conversations`: List of conversation JSON objects

**Returns:** List of all vector IDs

#### `ingest_from_file(file_path: str) -> List[str]`
Ingest conversations from a JSON file.

**Parameters:**
- `file_path`: Path to JSON file

**Returns:** List of vector IDs

#### `search_conversations(query: str, top_k: int = 5, filter: Optional[Dict] = None) -> List[Dict]`
Search for conversations using text query.

**Parameters:**
- `query`: Search query text
- `top_k`: Number of results to return
- `filter`: Optional metadata filter

**Returns:** List of formatted search results

#### `get_stats() -> Dict`
Get index statistics.

**Returns:** Dictionary with index statistics

## Data Formats

### Conversation JSON Format

The system supports multiple JSON formats:

#### Format 1: Standard Messages Array
```json
{
  "id": "conv_001",
  "timestamp": "2024-01-15T10:30:00Z",
  "messages": [
    {
      "speaker": "user",
      "content": "Hello",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Format 2: Direct Message Array
```json
[
  {
    "role": "user",
    "message": "Hello",
    "time": "2024-01-15T10:30:00Z"
  }
]
```

#### Format 3: Conversation Wrapper
```json
{
  "conversation": [
    {
      "from": "user",
      "text": "Hello"
    }
  ]
}
```

### Vector Document Structure

Each document stored in Pinecone has the following structure:

```python
{
  "id": "unique_document_id",
  "values": [0.1, 0.2, ...],  # Embedding vector
  "metadata": {
    "text": "document_text",      # Truncated to 1000 chars
    "type": "full_conversation|topic|summary",
    "timestamp": "2024-01-15T10:30:00Z",
    "message_count": 5,
    "has_bot": True,
    "has_human": True,
    "topics": ["topic1", "topic2"],
    "sentiment": "positive",
    "entity_count": 3,
    "conversation_id": "original_id"
  }
}
```

## Error Handling

All methods include comprehensive error handling:

- **Configuration Errors**: Validated on initialization
- **Network Errors**: Automatic retry logic where applicable
- **JSON Parsing Errors**: Graceful fallback to string representation
- **API Errors**: Detailed error messages and logging
- **Vector Database Errors**: Connection and operation error handling

## Performance Considerations

- **Batch Processing**: Embeddings generated in batches
- **Memory Management**: Text truncated for metadata storage
- **Rate Limiting**: Respects API rate limits
- **Connection Pooling**: Efficient connection management
- **Error Recovery**: Continues processing on individual failures