# Configuration Guide

## AI Provider Selection

The application supports two AI providers: **OpenAI** and **Azure OpenAI**. Choose the one that best fits your needs.

## Environment Variables

Create a `.env` file in the `config/` directory with the appropriate configuration for your chosen provider.

### Provider Selection

```env
# Choose your AI provider (required)
AI_PROVIDER=openai  # or "azure" for Azure OpenAI
```

## OpenAI Configuration (AI_PROVIDER=openai)

### Required Variables

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key
```

### Optional Variables

```env
# Model selection (defaults shown)
OPENAI_MODEL=text-embedding-3-small       # Embedding model
OPENAI_CHAT_MODEL=gpt-3.5-turbo          # Chat model for analysis
```

**Supported Models:**
- **Embedding Models**: `text-embedding-3-small` (1536D), `text-embedding-3-large` (3072D), `text-embedding-ada-002` (1536D)
- **Chat Models**: `gpt-3.5-turbo`, `gpt-4`, `gpt-4o`, `gpt-4o-mini`

## Azure OpenAI Configuration (AI_PROVIDER=azure)

### Required Variables

```env
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment_name
AZURE_OPENAI_API_VERSION=2024-02-01
```

**Details:**
- `AZURE_OPENAI_API_KEY`: Your Azure OpenAI API key from the Azure portal
- `AZURE_OPENAI_ENDPOINT`: The endpoint URL for your Azure OpenAI resource
- `AZURE_OPENAI_DEPLOYMENT_NAME`: Name of your deployed model (must support embeddings)
- `AZURE_OPENAI_API_VERSION`: API version to use (recommended: 2024-02-01)

#### Pinecone Configuration

```env
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=conversation-vectors
```

**Details:**
- `PINECONE_API_KEY`: Your Pinecone API key from the Pinecone console
- `PINECONE_INDEX_NAME`: Name for your vector index (will be created if doesn't exist)

### Optional Variables

```env
PINECONE_ENVIRONMENT=us-east-1-aws
```

- `PINECONE_ENVIRONMENT`: Pinecone environment (auto-detected if not provided)

## Pinecone Configuration (Always Required)

```env
# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=conversation-vectors
```

Optional:
```env
PINECONE_ENVIRONMENT=us-east-1-aws  # Auto-detected if not provided
```

## Provider Setup Guides

## OpenAI Setup

### 1. Create OpenAI Account

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up for an account or log in
3. Add billing information if required

### 2. Generate API Key

1. Navigate to [API Keys](https://platform.openai.com/account/api-keys)
2. Click "Create new secret key"
3. Copy the API key (this becomes `OPENAI_API_KEY`)
4. **Important**: Store the key securely, as it won't be shown again

### 3. Model Access

- **text-embedding-3-small**: Available to all users
- **gpt-3.5-turbo**: Available to all users
- **GPT-4 models**: May require usage tier upgrade

## Azure OpenAI Setup

### 1. Create Azure OpenAI Resource

1. Go to the [Azure Portal](https://portal.azure.com)
2. Create a new "Azure OpenAI" resource
3. Choose your subscription, resource group, and region
4. Select the pricing tier (Standard recommended)

### 2. Deploy a Model

1. Navigate to your Azure OpenAI resource
2. Go to "Model deployments" in the left menu
3. Click "Create new deployment"
4. Choose a model that supports embeddings (recommended: `text-embedding-ada-002`)
5. Give your deployment a name (this becomes `AZURE_OPENAI_DEPLOYMENT_NAME`)

### 3. Get API Keys and Endpoint

1. In your Azure OpenAI resource, go to "Keys and Endpoint"
2. Copy one of the API keys (this becomes `AZURE_OPENAI_API_KEY`)
3. Copy the endpoint URL (this becomes `AZURE_OPENAI_ENDPOINT`)

### Recommended Model Deployments

For best results, deploy these models:

- **text-embedding-ada-002**: For generating embeddings
- **gpt-35-turbo** or **gpt-4**: For conversation analysis (optional, can use same model for both)

## Pinecone Setup

### 1. Create Pinecone Account

1. Go to [Pinecone](https://www.pinecone.io/)
2. Sign up for an account
3. Choose the free tier to get started

### 2. Get API Key

1. In the Pinecone console, go to "API Keys"
2. Copy your API key (this becomes `PINECONE_API_KEY`)

### 3. Index Configuration

The application will automatically create an index with these settings:
- **Dimension**: 1536 (matches text-embedding-ada-002)
- **Metric**: cosine
- **Cloud**: AWS
- **Region**: us-east-1

You can customize these in the code if needed.

## Configuration Validation

The application validates configuration based on your selected provider:

```python
from src import Config

config = Config()
print(f"Using provider: {config.ai_provider}")
if not config.validate():
    print("Missing fields:", config.get_missing_fields())
```

Common validation errors:
- **Missing AI_PROVIDER**: Must be set to "openai" or "azure"
- **OpenAI**: Missing `OPENAI_API_KEY`
- **Azure OpenAI**: Missing API key, endpoint, or deployment name
- **Pinecone**: Missing API key (always required)

## Environment File Examples

### OpenAI Development Environment
```env
# Provider selection
AI_PROVIDER=openai

# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# Pinecone
PINECONE_API_KEY=xyz789...
PINECONE_INDEX_NAME=conversations-dev
```

### Azure OpenAI Development Environment
```env
# Provider selection
AI_PROVIDER=azure

# Azure OpenAI
AZURE_OPENAI_API_KEY=abc123...
AZURE_OPENAI_ENDPOINT=https://my-dev-openai.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=text-embedding-ada-002-dev
AZURE_OPENAI_API_VERSION=2024-02-01

# Pinecone
PINECONE_API_KEY=xyz789...
PINECONE_INDEX_NAME=conversations-dev
```

### Production Environment (OpenAI)
```env
# Provider selection
AI_PROVIDER=openai

# OpenAI
OPENAI_API_KEY=${OPENAI_API_KEY}
OPENAI_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# Pinecone
PINECONE_API_KEY=${PINECONE_KEY}
PINECONE_INDEX_NAME=conversations-prod
```

## Security Best Practices

### Environment Variables
- Never commit `.env` files to version control
- Use different credentials for development and production
- Rotate API keys regularly
- Use environment variable injection in production

### File Permissions
```bash
chmod 600 config/.env  # Read/write for owner only
```

### Azure OpenAI Security
- Enable IP restrictions if possible
- Monitor API usage and set spending limits
- Use managed identity in Azure environments

### Pinecone Security
- Use separate indexes for different environments
- Monitor vector uploads and queries
- Set up usage alerts

## Troubleshooting

### Configuration Issues

#### "Missing required configuration fields"
- Check that all required environment variables are set
- Verify the `.env` file path is correct (`config/.env`)
- Ensure no typos in variable names

#### "Invalid endpoint URL"
- Verify the Azure OpenAI endpoint format
- Ensure it ends with `/` or follows the correct pattern
- Check for extra spaces or characters

#### "Authentication failed"
- Verify API keys are correct and not expired
- Check that the Azure OpenAI resource is active
- Ensure Pinecone account is in good standing

### Connection Issues

#### "Failed to connect to Azure OpenAI"
- Check internet connectivity
- Verify firewall settings
- Ensure Azure OpenAI service is available in your region

#### "Pinecone connection failed"
- Verify API key format
- Check Pinecone service status
- Ensure index creation permissions

### Model Issues

#### "Deployment not found"
- Verify the deployment name matches exactly
- Ensure the model is fully deployed and ready
- Check that the deployment supports the required operations

#### "Quota exceeded"
- Check Azure OpenAI quota limits
- Monitor token usage
- Consider upgrading to higher tier if needed

## Environment-Specific Configurations

### Docker Configuration
```dockerfile
ENV AZURE_OPENAI_API_KEY=${AZURE_OPENAI_API_KEY}
ENV AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT}
ENV AZURE_OPENAI_DEPLOYMENT_NAME=${AZURE_OPENAI_DEPLOYMENT_NAME}
ENV PINECONE_API_KEY=${PINECONE_API_KEY}
ENV PINECONE_INDEX_NAME=${PINECONE_INDEX_NAME}
```

### Kubernetes ConfigMap
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: conversation-ingest-config
data:
  AZURE_OPENAI_ENDPOINT: "https://prod-openai.openai.azure.com/"
  AZURE_OPENAI_DEPLOYMENT_NAME: "text-embedding-ada-002"
  AZURE_OPENAI_API_VERSION: "2024-02-01"
  PINECONE_INDEX_NAME: "conversations-prod"
```