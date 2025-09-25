from .config import Config
from .ai_client_interface import AIClientInterface
from .azure_openai_client import AzureOpenAIClient
from .openai_client import OpenAIClient

class AIClientFactory:
    """Factory for creating AI clients based on configuration."""

    @staticmethod
    def create_client(config: Config) -> AIClientInterface:
        """Create appropriate AI client based on configuration."""
        if config.ai_provider == 'azure':
            return AzureOpenAIClient(config)
        elif config.ai_provider == 'openai':
            return OpenAIClient(config)
        else:
            raise ValueError(f"Unsupported AI provider: {config.ai_provider}. Must be 'azure' or 'openai'")

    @staticmethod
    def get_supported_providers() -> list[str]:
        """Get list of supported AI providers."""
        return ['azure', 'openai']