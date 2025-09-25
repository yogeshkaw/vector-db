# Conversation Vector Database Ingestion Pipeline

A Python application that ingests conversational data from JSON files into Pinecone vector database using Azure OpenAI or OpenAI for text processing and embedding generation.

## Features

- 📥 **JSON Conversation Ingestion**: Process conversations in various JSON formats
- 🤖 **LLM-powered Information Extraction**: Extract topics, entities, and summaries using Azure OpenAI or OpenAI
- 🔍 **Semantic Search**: Search conversations using natural language queries
- 📊 **Conversation Analytics**: Automatic sentiment analysis and metadata extraction
- ⚡ **Batch Processing**: Efficient batch processing of multiple conversations
- 🎯 **Flexible Vector Storage**: Multiple document types per conversation (full text, topics, summaries)

## Prerequisites

- Python 3.8+
- **AI Provider** (choose one):
  - Azure OpenAI account with deployment, OR
  - OpenAI API account with API key
- Pinecone account and API key

## Installation

1. Clone or download the project:
```bash
cd vectore_db
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp config/.env.example config/.env
# Edit config/.env with your credentials
```

## Configuration

Create a `.env` file in the `config/` directory. Choose one of the AI providers:

### Option 1: Using OpenAI (Recommended)

```env
# AI Provider Selection
AI_PROVIDER=openai

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=conversation-vectors
```

### Option 2: Using Azure OpenAI

```env
# AI Provider Selection
AI_PROVIDER=azure

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment_name
AZURE_OPENAI_API_VERSION=2024-02-01

# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=conversation-vectors
```

## Quick Start

### 1. Initial Setup
Run the setup script to validate configuration and initialize your vector database:
```bash
python setup.py
```

This will:
- ✅ Validate your configuration
- 🔗 Test AI provider connection (Azure OpenAI or OpenAI)
- 🗄️ Create Pinecone index with proper dimensions
- 🧪 Run connectivity tests with sample data
- 📊 Display index statistics

### 2. Setup Options
```bash
# Validate configuration only
python setup.py --validate-only

# Skip test data during setup
python setup.py --no-test-data
```

## Usage

### Command Line Interface

#### 1. Ingest Conversations
```bash
python main.py --action ingest --file examples/sample_conversation.json
```

#### 2. Search Conversations
```bash
python main.py --action search --query "login problems" --top-k 5
```

#### 3. Get Index Statistics
```bash
python main.py --action stats
```

### Programmatic Usage

```python
from src import Config, ConversationIngestionPipeline

# Initialize
config = Config()
pipeline = ConversationIngestionPipeline(config)

# Setup index
pipeline.setup_index()

# Ingest from file
vector_ids = pipeline.ingest_from_file('path/to/conversations.json')

# Search
results = pipeline.search_conversations("user login issues", top_k=5)

# Get stats
stats = pipeline.get_stats()
```

## JSON Format Support

The application supports various JSON conversation formats:

### Format 1: Messages Array
```json
{
  "conversations": [
    {
      "id": "conv_001",
      "messages": [
        {
          "speaker": "user",
          "content": "Hello, I need help",
          "timestamp": "2024-01-15T10:30:00Z"
        },
        {
          "speaker": "bot",
          "content": "How can I assist you?",
          "timestamp": "2024-01-15T10:30:15Z"
        }
      ]
    }
  ]
}
```

### Format 2: Direct Message Array
```json
[
  {
    "role": "user",
    "message": "I have a question",
    "time": "2024-01-15T10:30:00Z"
  },
  {
    "role": "assistant",
    "message": "I'm here to help",
    "time": "2024-01-15T10:30:15Z"
  }
]
```

### Format 3: Single Conversation Object
```json
{
  "conversation": [
    {
      "from": "user",
      "text": "Help me please"
    },
    {
      "from": "bot",
      "text": "Of course!"
    }
  ]
}
```

## How It Works

1. **Text Extraction**: Converts JSON conversations to readable text format
2. **LLM Analysis**: Uses your chosen AI provider (Azure OpenAI or OpenAI) to extract:
   - Main topics discussed
   - Key questions and solutions
   - Sentiment analysis
   - Named entities (people, dates, products)
   - Conversation summary
3. **Document Preparation**: Creates multiple documents per conversation:
   - Full conversation text
   - Individual topic documents
   - Summary document
4. **Embedding Generation**: Generates vector embeddings using your AI provider
5. **Vector Storage**: Stores vectors in Pinecone with rich metadata
6. **Search**: Enables semantic search across all stored conversations

## Project Structure

```
vectore_db/
├── src/
│   ├── __init__.py
│   ├── config.py                    # Configuration management
│   ├── azure_openai_client.py       # Azure OpenAI integration
│   ├── openai_client.py            # OpenAI integration
│   ├── ai_client_interface.py      # AI provider interface
│   ├── ai_client_factory.py        # AI provider factory
│   ├── conversation_processor.py    # JSON processing and text extraction
│   ├── pinecone_client.py          # Pinecone vector database client
│   └── ingestion_pipeline.py       # Main ingestion orchestration
├── config/
│   └── .env.example                # Environment variables template
├── docs/
│   ├── SETUP_GUIDE.md              # Comprehensive setup instructions
│   ├── CONFIGURATION.md            # Configuration details
│   ├── API_REFERENCE.md            # API documentation
│   ├── TESTING.md                  # Testing guide and framework
│   ├── ARCHITECTURE.md             # System architecture documentation
│   └── HOW_IT_WORKS.md             # Detailed workflow explanation
├── examples/
│   └── sample_conversation.json    # Sample conversation data
├── main.py                         # CLI application
├── setup.py                       # Database setup and validation
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Advanced Features

### Custom Filtering
Search with metadata filters:
```python
results = pipeline.search_conversations(
    "pricing questions",
    top_k=10,
    filter={"sentiment": "positive", "has_bot": True}
)
```

### Batch Processing
Process multiple conversation files:
```python
conversations = [conv1, conv2, conv3]
vector_ids = pipeline.process_conversations_batch(conversations)
```

### Metadata Fields
Each stored vector includes:
- `timestamp`: Processing time
- `message_count`: Number of messages in conversation
- `has_bot/has_human`: Participant detection
- `topics`: Extracted topics (up to 5)
- `sentiment`: Conversation sentiment
- `entity_count`: Number of extracted entities
- `conversation_id`: Original conversation ID (if available)

## Error Handling

The application includes comprehensive error handling:
- Configuration validation
- Network error recovery
- JSON parsing error handling
- Graceful LLM failure handling (continues with basic processing)
- Pinecone connection error handling

## Performance Considerations

- Batch embedding generation for efficiency
- Configurable batch sizes for Pinecone uploads
- Text truncation for metadata (1000 char limit)
- Limited topic documents (max 3 per conversation)
- Connection pooling and retry logic

## Troubleshooting

### Common Issues

1. **Configuration Errors**: Ensure all required environment variables are set
2. **Azure OpenAI Quota**: Check your API usage and rate limits
3. **Pinecone Index Issues**: Verify index name and dimensions match
4. **JSON Format Issues**: Check that your JSON follows supported formats

### Debug Mode
Add debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📚 Documentation

### Core Documentation
- **[Setup Guide](docs/SETUP_GUIDE.md)** - Complete setup instructions with troubleshooting
- **[Configuration Guide](docs/CONFIGURATION.md)** - Detailed configuration options and examples
- **[API Reference](docs/API_REFERENCE.md)** - Complete API documentation for all classes and methods

### Architecture & Design
- **[System Architecture](docs/ARCHITECTURE.md)** - High-level system design, components, and scalability
- **[How It Works](docs/HOW_IT_WORKS.md)** - Step-by-step workflow explanation with examples

### Testing & Quality
- **[Testing Guide](docs/TESTING.md)** - Comprehensive testing framework and best practices

### Quick Links
- [Supported JSON Formats](docs/HOW_IT_WORKS.md#input-processing)
- [Vector Document Structure](docs/ARCHITECTURE.md#vector-document-structure)
- [Performance Characteristics](docs/ARCHITECTURE.md#performance-characteristics)
- [Troubleshooting Common Issues](docs/SETUP_GUIDE.md#troubleshooting-setup)

## License

This project is provided as-is for educational and development purposes.