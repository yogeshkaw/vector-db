# System Architecture

## Overview

The Conversation Vector Database is a sophisticated system designed to ingest, process, and search conversational data using semantic embeddings. It combines Azure OpenAI for natural language processing with Pinecone for high-performance vector storage and retrieval.

## Architecture Diagram

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Input Layer   │    │  Processing Layer │    │  Storage Layer  │
├─────────────────┤    ├──────────────────┤    ├─────────────────┤
│ • JSON Files    │    │ • Text Extraction│    │ • Pinecone DB   │
│ • API Responses │────▶│ • LLM Analysis   │────▶│ • Vector Index  │
│ • Raw Text      │    │ • Embedding Gen  │    │ • Metadata      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Application Layer                            │
├─────────────────┬─────────────────┬─────────────────┬───────────┤
│ • CLI Interface │ • Search API    │ • Batch Process │ • Stats   │
│ • Setup Script  │ • Real-time     │ • File Ingest  │ • Health  │
└─────────────────┴─────────────────┴─────────────────┴───────────┘
```

## Core Components

### 1. Configuration Management (`Config`)

**Responsibilities:**
- Environment variable validation
- Service credential management
- Configuration consistency checking

**Key Features:**
- Multi-environment support (dev/prod)
- Automatic validation on initialization
- Secure credential handling

```python
# Configuration validation flow
Config() → validate() → get_missing_fields() → Environment Setup
```

### 2. Conversation Processor (`ConversationProcessor`)

**Responsibilities:**
- Multi-format JSON parsing (standard JSON + Python dict format)
- Text extraction from various conversation structures
- Metadata generation and enrichment

**Supported Formats:**
```json
// Format 1: Standard messages
{"messages": [...]}

// Format 2: Transcript format (new)
{"transcript": [...]}

// Format 3: Direct conversation
{"conversation": [...]}

// Format 4: Raw message array
[{...}, {...}]
```

**Processing Pipeline:**
```
Raw Input → Format Detection → Text Extraction → Metadata Creation
```

### 3. Azure OpenAI Client (`AzureOpenAIClient`)

**Responsibilities:**
- Embedding generation using text-embedding-ada-002
- Conversation analysis and information extraction
- Rate limiting and error handling

**Services Used:**
- **Embeddings**: Convert text to 1536-dimensional vectors
- **Chat Completions**: Extract topics, sentiment, entities

**API Flow:**
```
Text Input → Azure OpenAI → Embeddings (1536D) → Vector Storage
```

### 4. Pinecone Client (`PineconeClient`)

**Responsibilities:**
- Vector database operations
- Index management and optimization
- Search with eventual consistency handling

**Key Features:**
- Automatic retry mechanism for eventual consistency
- Batch operations for efficiency
- Cosine similarity search

**Index Configuration:**
```yaml
Dimension: 1536
Metric: cosine
Cloud: AWS
Region: us-east-1
Type: Serverless
```

### 5. Ingestion Pipeline (`ConversationIngestionPipeline`)

**Responsibilities:**
- End-to-end conversation processing orchestration
- Document preparation and vectorization
- Batch processing capabilities

**Processing Flow:**
```
File Input → Parse → Extract → Analyze → Embed → Store → Return IDs
```

## Data Flow Architecture

### 1. Ingestion Flow

```
┌───────────────┐
│ Input Source  │
│ • JSON File   │
│ • API Response│
│ • Raw Data    │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Format Parser │
│ • JSON Parser │
│ • Dict Parser │
│ • Error Handle│
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Text Extractor│
│ • Role Filter │
│ • Content Merge│
│ • Clean Format│
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ LLM Analyzer  │
│ • Topic Extract│
│ • Sentiment   │
│ • Entity Recog│
│ • Summarize   │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Doc Preparer  │
│ • Main Doc    │
│ • Topic Docs  │
│ • Summary Doc │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Embedding Gen │
│ • Batch Embed │
│ • 1536D Vector│
│ • Error Handle│
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Vector Store  │
│ • Pinecone    │
│ • Metadata    │
│ • Index Update│
└───────────────┘
```

### 2. Search Flow

```
┌───────────────┐
│ Search Query  │
│ • Natural Lang│
│ • Keywords    │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Query Embed   │
│ • Generate Vec│
│ • 1536D Vector│
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Vector Search │
│ • Cosine Sim  │
│ • Top-K       │
│ • Filtering   │
└───────┬───────┘
        │
        ▼
┌───────────────┐
│ Result Format │
│ • Score Rank  │
│ • Metadata    │
│ • Text Snippet│
└───────────────┘
```

## Storage Architecture

### Vector Document Structure

Each conversation is stored as multiple related documents:

```json
{
  "id": "conv_hash_timestamp",
  "values": [0.1, 0.2, ...], // 1536D embedding
  "metadata": {
    "text": "conversation_text",
    "type": "full_conversation|topic|summary",
    "timestamp": "2024-01-15T10:30:00Z",
    "message_count": 5,
    "has_bot": true,
    "has_human": true,
    "topics": ["topic1", "topic2"],
    "sentiment": "positive|negative|neutral",
    "entity_count": 3,
    "conversation_id": "original_id"
  }
}
```

### Document Types

1. **Full Conversation** - Complete conversation text
2. **Topic Documents** - Individual extracted topics (max 3)
3. **Summary Document** - AI-generated conversation summary

### Index Strategy

```
Index Name: {PINECONE_INDEX_NAME}
├── Namespace: default
├── Vectors: ~1M (free tier)
├── Dimensions: 1536
├── Metric: cosine
└── Metadata Fields:
    ├── text (searchable)
    ├── type (filterable)
    ├── timestamp (filterable)
    ├── topics (filterable)
    └── sentiment (filterable)
```

## Scalability Architecture

### Horizontal Scaling

**Processing Layer:**
- Stateless design enables easy horizontal scaling
- Batch processing for efficiency
- Async operations where applicable

**Storage Layer:**
- Pinecone handles scaling automatically
- Serverless architecture
- Global distribution

### Performance Optimizations

**Embedding Generation:**
- Batch API calls (up to 16 texts per call)
- Connection pooling
- Retry logic with exponential backoff

**Vector Operations:**
- Batch upserts (100 vectors per batch)
- Eventual consistency handling
- Efficient metadata filtering

**Memory Management:**
- Text truncation for metadata (1000 chars)
- Limited topic documents (3 per conversation)
- Streaming for large files

## Security Architecture

### Data Protection

**In Transit:**
- HTTPS for all API communications
- TLS 1.2+ for database connections
- API key authentication

**At Rest:**
- Pinecone provides encryption at rest
- No sensitive data stored in metadata
- Configurable data retention

### Access Control

**API Security:**
- Azure OpenAI API keys
- Pinecone API keys
- Environment-based configuration

**Data Access:**
- Namespace isolation
- Metadata filtering
- Query-level access control

## Reliability Architecture

### Error Handling

**Network Failures:**
- Automatic retry with exponential backoff
- Circuit breaker pattern
- Graceful degradation

**Data Processing:**
- Input validation and sanitization
- Fallback processing on LLM failures
- Partial success handling

### Monitoring

**Health Checks:**
- Service connectivity validation
- Index health monitoring
- Configuration verification

**Metrics:**
- Processing latency
- Error rates
- Vector count tracking
- API usage monitoring

## Deployment Architecture

### Development Environment

```yaml
Components:
  - Local Python environment
  - Development Azure OpenAI resource
  - Development Pinecone index
  - Local file storage

Configuration:
  - config/.env (development credentials)
  - Reduced quotas and limits
  - Enhanced logging
```

### Production Environment

```yaml
Components:
  - Container deployment (Docker)
  - Production Azure OpenAI resource
  - Production Pinecone index
  - Cloud file storage

Configuration:
  - Environment variables
  - Production quotas
  - Monitoring and alerting
  - Backup and recovery
```

### Container Architecture

```dockerfile
# Multi-stage build
FROM python:3.9-slim as builder
# Install dependencies

FROM python:3.9-slim as runtime
# Copy application and run
COPY --from=builder /app /app
WORKDIR /app
CMD ["python", "main.py"]
```

## Extension Points

### Custom Processors

```python
class CustomProcessor(ConversationProcessor):
    def extract_conversation_text(self, data):
        # Custom extraction logic
        pass
```

### Custom Embeddings

```python
class CustomEmbedder:
    def generate_embeddings(self, texts):
        # Custom embedding logic
        pass
```

### Custom Storage

```python
class CustomVectorStore:
    def upsert_vectors(self, vectors):
        # Custom storage logic
        pass
```

## Performance Characteristics

### Throughput

- **Ingestion**: ~10-50 conversations/minute (depends on content size)
- **Search**: ~100-500 queries/second
- **Embedding Generation**: ~1000 texts/minute

### Latency

- **End-to-end Ingestion**: 10-30 seconds per conversation
- **Search Queries**: 200-1000ms
- **Embedding Generation**: 1-3 seconds per batch

### Resource Usage

- **Memory**: 100-500MB during processing
- **CPU**: Moderate (I/O bound operations)
- **Network**: High during batch operations
- **Storage**: ~1KB per vector + metadata

## Future Architecture Considerations

### Planned Enhancements

1. **Real-time Processing**: WebSocket API for live conversations
2. **Advanced Analytics**: Trend analysis and conversation insights
3. **Multi-modal Support**: Audio, video, and image processing
4. **Federation**: Multi-index search across datasets
5. **ML Pipeline**: Custom model training and fine-tuning

### Scalability Roadmap

1. **Phase 1**: Current single-instance deployment
2. **Phase 2**: Microservices architecture
3. **Phase 3**: Distributed processing with queue systems
4. **Phase 4**: Multi-region deployment with replication

This architecture provides a solid foundation for conversational AI applications while maintaining flexibility for future enhancements and scaling requirements.