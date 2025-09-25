# Setup Guide

This guide walks you through setting up the Conversation Vector Database from scratch.

## 🚀 Quick Setup

### 1. Prerequisites Check
```bash
python --version  # Should be 3.8+
pip --version     # Should be available
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# Copy and edit the environment file
cp config/.env.example config/.env

# Edit config/.env with your credentials
nano config/.env  # or use your preferred editor
```

### 4. Run Setup Script
```bash
# Run full setup with validation
python setup.py

# Or validate configuration only
python setup.py --validate-only

# Or setup without test data
python setup.py --no-test-data
```

## 📋 Detailed Setup Process

### Environment Configuration

The setup requires these credentials:

#### Azure OpenAI
1. **API Key**: From Azure Portal → Your OpenAI Resource → Keys and Endpoint
2. **Endpoint**: The full URL (e.g., `https://your-resource.openai.azure.com/`)
3. **Deployment Name**: Name of your deployed embedding model
4. **API Version**: Recommended `2024-02-01`

#### Pinecone
1. **API Key**: From Pinecone Console → API Keys
2. **Index Name**: Choose a unique name (e.g., `conversation-vectors`)

### Setup Script Features

The setup script (`setup.py`) performs these operations:

#### ✅ Configuration Validation
- Verifies all required environment variables
- Tests connectivity to both services
- Validates API credentials

#### 🗄️ Index Creation
- Creates Pinecone index with correct schema
- Sets proper dimensions (1536 for text-embedding-ada-002)
- Configures cosine similarity metric
- Sets up serverless infrastructure

#### 🧪 Functionality Testing
- Uploads sample vectors with indexing delay handling
- Tests search functionality with automatic retry for eventual consistency
- Validates metadata structure
- Cleans up test data

#### 📊 Health Check
- Verifies index is operational
- Reports configuration details
- Provides next steps

## 🛠️ Index Management

### Using the Management Script

```bash
# List all indexes
python scripts/manage_index.py --action list

# Create new index
python scripts/manage_index.py --action create --name my-index --dimension 1536

# Get index information
python scripts/manage_index.py --action info --name my-index

# Get detailed statistics
python scripts/manage_index.py --action stats

# Run health check
python scripts/manage_index.py --action health

# Create backup
python scripts/manage_index.py --action backup --output backup.json

# Delete index (requires confirmation)
python scripts/manage_index.py --action delete --name my-index

# Display comprehensive summary
python scripts/manage_index.py --action summary
```

### Database Schema

The system creates vectors with this metadata structure:

```python
{
    "text": "Conversation excerpt (max 1000 chars)",
    "type": "full_conversation|topic|summary",
    "timestamp": "2024-01-15T10:30:00Z",
    "message_count": 5,
    "has_bot": True,
    "has_human": True,
    "topics": ["support", "account"],
    "sentiment": "positive|negative|neutral",
    "entity_count": 3,
    "conversation_id": "conv_12345",
    "language": "en",
    "source": "chat_system"
}
```

## 🔧 Troubleshooting Setup

### Common Issues

#### "Missing required configuration fields"
**Cause**: Environment variables not set
**Solution**:
```bash
# Check your .env file
cat config/.env

# Verify all required fields are present and have values
python setup.py --validate-only
```

#### "Azure OpenAI connection failed"
**Causes & Solutions**:
- **Invalid API Key**: Check key in Azure Portal
- **Wrong Endpoint**: Ensure format is `https://resource.openai.azure.com/`
- **Deployment Not Ready**: Wait for model deployment to complete
- **Quota Exceeded**: Check usage limits in Azure Portal

#### "Pinecone connection failed"
**Causes & Solutions**:
- **Invalid API Key**: Verify in Pinecone Console
- **Network Issues**: Check firewall/proxy settings
- **Service Outage**: Check Pinecone status page

#### "Index creation failed"
**Causes & Solutions**:
- **Name Conflict**: Index already exists (use `--force` to recreate)
- **Invalid Dimension**: Must match embedding model (1536 for text-embedding-ada-002)
- **Permission Issues**: Verify Pinecone account has index creation rights

### Advanced Configuration

#### Custom Embedding Dimensions
```bash
# For different embedding models
python setup.py --dimension 768   # For smaller models
python setup.py --dimension 3072  # For larger models
```

#### Production Settings
```bash
# Environment-specific index names
export PINECONE_INDEX_NAME="conversations-prod"
export AZURE_OPENAI_DEPLOYMENT_NAME="production-embedding-model"
```

#### Docker Setup
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Setup during container build
RUN python setup.py --no-test-data

CMD ["python", "main.py", "--action", "search"]
```

## 📊 Verification Steps

After setup, verify everything works:

### 1. Check Index Health
```bash
python scripts/manage_index.py --action health
```

### 2. Test Basic Ingestion
```bash
python main.py --action ingest --file examples/sample_conversation.json
```

### 3. Test Search
```bash
python main.py --action search --query "account help"
```

### 4. View Statistics
```bash
python main.py --action stats
```

## 🔄 Maintenance

### Regular Health Checks
```bash
# Weekly health check
python scripts/manage_index.py --action health

# Monthly backup
python scripts/manage_index.py --action backup --output backup_$(date +%Y%m%d).json
```

### Monitoring
- Track vector count growth
- Monitor search latency
- Watch API usage quotas
- Check index fullness

### Scaling Considerations
- **Vector Limits**: Free Pinecone allows 1M vectors
- **API Quotas**: Monitor Azure OpenAI usage
- **Performance**: Consider namespaces for large datasets

## 🆘 Getting Help

### Logs and Debugging
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python setup.py

# Check specific errors
python -c "from src import Config; print(Config().validate())"
```

### Common Commands Reference
```bash
# Full setup
python setup.py

# Validate only
python setup.py --validate-only

# Management operations
python scripts/manage_index.py --action [list|create|delete|info|stats|health]

# Application operations
python main.py --action [ingest|search|stats] [options]
```

### Support Resources
- **Configuration Issues**: Check `docs/CONFIGURATION.md`
- **API Reference**: Check `docs/API_REFERENCE.md`
- **Azure OpenAI Docs**: https://docs.microsoft.com/azure/openai/
- **Pinecone Docs**: https://docs.pinecone.io/

## ✅ Setup Completion Checklist

- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Environment configured (`config/.env` with all credentials)
- [ ] Setup script executed successfully (`python setup.py`)
- [ ] Health check passed (`python scripts/manage_index.py --action health`)
- [ ] Sample data ingested (`python main.py --action ingest --file examples/sample_conversation.json`)
- [ ] Search tested (`python main.py --action search --query "test"`)
- [ ] Statistics retrieved (`python main.py --action stats`)

🎉 **Setup Complete!** Your conversation vector database is ready for production use.