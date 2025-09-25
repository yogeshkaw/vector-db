from abc import ABC, abstractmethod
from typing import List, Dict, Any

class AIClientInterface(ABC):
    """Abstract interface for AI clients (Azure OpenAI, OpenAI, etc.)"""

    @abstractmethod
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts."""
        pass

    @abstractmethod
    def extract_conversation_info(self, conversation_text: str) -> Dict[str, Any]:
        """Extract structured information from conversation."""
        pass