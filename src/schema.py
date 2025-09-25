"""
Database schema definitions for Pinecone vector database
Defines the structure and metadata fields for conversation vectors
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class VectorMetadata:
    """Standard metadata structure for conversation vectors."""

    # Core fields
    text: str                           # Truncated text content (max 1000 chars)
    type: str                          # Document type: full_conversation, topic, summary
    timestamp: str                     # ISO format timestamp

    # Conversation analytics
    message_count: int = 0             # Number of messages in conversation
    has_bot: bool = False              # Contains bot/assistant messages
    has_human: bool = False            # Contains human/user messages
    sentiment: str = "neutral"         # positive, negative, neutral

    # Content analysis
    topics: List[str] = None           # Extracted topics (max 5)
    entity_count: int = 0              # Number of entities found

    # Optional identifiers
    conversation_id: Optional[str] = None  # Original conversation ID
    session_id: Optional[str] = None       # Session identifier
    user_id: Optional[str] = None          # User identifier

    # Additional context
    language: str = "en"               # Language code
    source: str = "unknown"            # Data source identifier

    def __post_init__(self):
        """Ensure topics is initialized as empty list if None."""
        if self.topics is None:
            self.topics = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Pinecone metadata."""
        data = asdict(self)

        # Ensure text is truncated
        if len(data['text']) > 1000:
            data['text'] = data['text'][:1000]

        # Limit topics to 5 items
        if len(data['topics']) > 5:
            data['topics'] = data['topics'][:5]

        # Remove None values
        return {k: v for k, v in data.items() if v is not None}

@dataclass
class ConversationDocument:
    """Structure for a document to be indexed."""

    id: str                            # Unique document ID
    text: str                          # Full text content
    embedding: List[float] = None      # Vector embedding (populated during indexing)
    metadata: VectorMetadata = None    # Document metadata

    def __post_init__(self):
        """Initialize metadata if not provided."""
        if self.metadata is None:
            self.metadata = VectorMetadata(
                text=self.text[:1000],
                type="unknown",
                timestamp=datetime.now().isoformat()
            )

    def to_pinecone_vector(self) -> Dict[str, Any]:
        """Convert to Pinecone vector format."""
        if self.embedding is None:
            raise ValueError("Embedding must be set before converting to Pinecone format")

        return {
            "id": self.id,
            "values": self.embedding,
            "metadata": self.metadata.to_dict()
        }

class IndexSchema:
    """Schema definition for Pinecone index."""

    # Index configuration
    DIMENSION = 1536                   # Default for text-embedding-ada-002
    METRIC = "cosine"                  # Distance metric
    CLOUD = "aws"                      # Cloud provider
    REGION = "us-east-1"               # Default region

    # Document types
    DOC_TYPE_CONVERSATION = "full_conversation"
    DOC_TYPE_TOPIC = "topic"
    DOC_TYPE_SUMMARY = "summary"
    DOC_TYPE_QUESTION = "question"
    DOC_TYPE_ANSWER = "answer"

    # Sentiment values
    SENTIMENT_POSITIVE = "positive"
    SENTIMENT_NEGATIVE = "negative"
    SENTIMENT_NEUTRAL = "neutral"

    # Metadata field limits
    MAX_TEXT_LENGTH = 1000             # Max text in metadata
    MAX_TOPICS = 5                     # Max topics per document
    MAX_ID_LENGTH = 512                # Max ID length

    @classmethod
    def create_index_spec(cls, name: str, dimension: int = None) -> Dict[str, Any]:
        """Create index specification for Pinecone."""
        return {
            "name": name,
            "dimension": dimension or cls.DIMENSION,
            "metric": cls.METRIC,
            "spec": {
                "serverless": {
                    "cloud": cls.CLOUD,
                    "region": cls.REGION
                }
            }
        }

    @classmethod
    def validate_metadata(cls, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean metadata according to schema."""
        cleaned = {}

        # Required fields
        cleaned["text"] = str(metadata.get("text", ""))[:cls.MAX_TEXT_LENGTH]
        cleaned["type"] = str(metadata.get("type", "unknown"))
        cleaned["timestamp"] = str(metadata.get("timestamp", datetime.now().isoformat()))

        # Numeric fields
        cleaned["message_count"] = max(0, int(metadata.get("message_count", 0)))
        cleaned["entity_count"] = max(0, int(metadata.get("entity_count", 0)))

        # Boolean fields
        cleaned["has_bot"] = bool(metadata.get("has_bot", False))
        cleaned["has_human"] = bool(metadata.get("has_human", False))

        # String fields with validation
        sentiment = str(metadata.get("sentiment", cls.SENTIMENT_NEUTRAL)).lower()
        if sentiment in [cls.SENTIMENT_POSITIVE, cls.SENTIMENT_NEGATIVE, cls.SENTIMENT_NEUTRAL]:
            cleaned["sentiment"] = sentiment
        else:
            cleaned["sentiment"] = cls.SENTIMENT_NEUTRAL

        # List fields
        topics = metadata.get("topics", [])
        if isinstance(topics, list):
            cleaned["topics"] = topics[:cls.MAX_TOPICS]
        else:
            cleaned["topics"] = []

        # Optional string fields
        for field in ["conversation_id", "session_id", "user_id", "source"]:
            if field in metadata and metadata[field] is not None:
                cleaned[field] = str(metadata[field])

        # Language field
        cleaned["language"] = str(metadata.get("language", "en"))[:10]

        return cleaned

    @classmethod
    def get_filter_examples(cls) -> Dict[str, Dict[str, Any]]:
        """Get example filter queries for different use cases."""
        return {
            "bot_conversations": {
                "has_bot": {"$eq": True}
            },
            "positive_sentiment": {
                "sentiment": {"$eq": cls.SENTIMENT_POSITIVE}
            },
            "recent_conversations": {
                "timestamp": {"$gte": "2024-01-01T00:00:00Z"}
            },
            "support_topics": {
                "topics": {"$in": ["support", "help", "issue"]}
            },
            "long_conversations": {
                "message_count": {"$gte": 5}
            },
            "full_conversations_only": {
                "type": {"$eq": cls.DOC_TYPE_CONVERSATION}
            },
            "specific_user": {
                "user_id": {"$eq": "user_123"}
            },
            "complex_filter": {
                "$and": [
                    {"has_bot": {"$eq": True}},
                    {"sentiment": {"$ne": cls.SENTIMENT_NEGATIVE}},
                    {"message_count": {"$gte": 3}}
                ]
            }
        }

# Utility functions for schema operations

def create_conversation_id(text_hash: str, timestamp: str) -> str:
    """Create a unique conversation ID."""
    import hashlib
    unique_str = f"{text_hash}_{timestamp}"
    return f"conv_{hashlib.md5(unique_str.encode()).hexdigest()[:12]}"

def create_topic_id(topic: str, conversation_id: str) -> str:
    """Create a unique topic document ID."""
    import hashlib
    unique_str = f"{topic}_{conversation_id}"
    return f"topic_{hashlib.md5(unique_str.encode()).hexdigest()[:12]}"

def create_summary_id(summary_hash: str, conversation_id: str) -> str:
    """Create a unique summary document ID."""
    import hashlib
    unique_str = f"{summary_hash}_{conversation_id}"
    return f"summary_{hashlib.md5(unique_str.encode()).hexdigest()[:12]}"

def validate_vector_id(vector_id: str) -> bool:
    """Validate that a vector ID meets Pinecone requirements."""
    if not vector_id or len(vector_id) > IndexSchema.MAX_ID_LENGTH:
        return False

    # Should contain only alphanumeric, hyphens, underscores
    import re
    return bool(re.match(r'^[a-zA-Z0-9_-]+$', vector_id))