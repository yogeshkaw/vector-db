import os
from dotenv import load_dotenv
from typing import Optional, Literal

# Load environment variables from config/.env and root .env
load_dotenv('config/.env')  # Load config/.env first
load_dotenv('.env', override=True)  # Then root .env with override

AIProvider = Literal['azure', 'openai']

class Config:
    def __init__(self):
        # AI Provider Selection (default to azure for backward compatibility)
        self.ai_provider: AIProvider = os.getenv('AI_PROVIDER', 'azure').lower()

        # Azure OpenAI Configuration
        self.azure_openai_api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.azure_openai_deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        self.azure_openai_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-01')

        # OpenAI Configuration
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.openai_model = os.getenv('OPENAI_MODEL', 'text-embedding-3-small')
        self.openai_chat_model = os.getenv('OPENAI_CHAT_MODEL', 'gpt-3.5-turbo')

        # Pinecone Configuration
        self.pinecone_api_key = os.getenv('PINECONE_API_KEY')
        self.pinecone_environment = os.getenv('PINECONE_ENVIRONMENT')
        self.pinecone_index_name = os.getenv('PINECONE_INDEX_NAME', 'conversation-vectors')

    def validate(self) -> bool:
        """Validate configuration based on selected AI provider."""
        # Pinecone is always required
        if not self.pinecone_api_key:
            return False

        if self.ai_provider == 'azure':
            azure_fields = [
                self.azure_openai_api_key,
                self.azure_openai_endpoint,
                self.azure_openai_deployment
            ]
            return all(field is not None for field in azure_fields)

        elif self.ai_provider == 'openai':
            return self.openai_api_key is not None

        else:
            # Invalid provider
            return False

    def get_missing_fields(self) -> list[str]:
        """Get list of missing configuration fields based on selected provider."""
        missing = []

        # Pinecone is always required
        if not self.pinecone_api_key:
            missing.append('PINECONE_API_KEY')

        if self.ai_provider == 'azure':
            if not self.azure_openai_api_key:
                missing.append('AZURE_OPENAI_API_KEY')
            if not self.azure_openai_endpoint:
                missing.append('AZURE_OPENAI_ENDPOINT')
            if not self.azure_openai_deployment:
                missing.append('AZURE_OPENAI_DEPLOYMENT_NAME')

        elif self.ai_provider == 'openai':
            if not self.openai_api_key:
                missing.append('OPENAI_API_KEY')

        else:
            missing.append('AI_PROVIDER (must be "azure" or "openai")')

        return missing

    def get_embedding_dimension(self) -> int:
        """Get expected embedding dimension based on provider and model."""
        if self.ai_provider == 'azure':
            return 1536  # text-embedding-ada-002
        elif self.ai_provider == 'openai':
            if 'text-embedding-3-small' in self.openai_model:
                return 1536
            elif 'text-embedding-3-large' in self.openai_model:
                return 3072
            elif 'text-embedding-ada-002' in self.openai_model:
                return 1536
            else:
                return 1536  # Default fallback
        return 1536