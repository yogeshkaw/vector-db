#!/usr/bin/env python3
"""
Unit tests for schema module
"""

import pytest
import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from src.schema import (
    VectorMetadata, ConversationDocument, IndexSchema,
    create_conversation_id, create_topic_id, create_summary_id,
    validate_vector_id
)

class TestVectorMetadata:
    """Test VectorMetadata dataclass."""

    def test_vector_metadata_creation_minimal(self):
        """Test creating metadata with minimal required fields."""
        metadata = VectorMetadata(
            text="Test conversation",
            type="full_conversation",
            timestamp="2024-01-15T10:30:00Z"
        )

        assert metadata.text == "Test conversation"
        assert metadata.type == "full_conversation"
        assert metadata.timestamp == "2024-01-15T10:30:00Z"
        assert metadata.topics == []  # Should initialize as empty list
        assert metadata.sentiment == "neutral"  # Default value

    def test_vector_metadata_creation_complete(self):
        """Test creating metadata with all fields."""
        metadata = VectorMetadata(
            text="Complete conversation",
            type="topic",
            timestamp="2024-01-15T10:30:00Z",
            message_count=5,
            has_bot=True,
            has_human=True,
            sentiment="positive",
            topics=["support", "login"],
            entity_count=3,
            conversation_id="conv_123",
            session_id="session_456",
            user_id="user_789",
            language="en",
            source="chat_system"
        )

        assert metadata.message_count == 5
        assert metadata.has_bot is True
        assert metadata.has_human is True
        assert metadata.sentiment == "positive"
        assert metadata.topics == ["support", "login"]
        assert metadata.entity_count == 3
        assert metadata.conversation_id == "conv_123"

    def test_vector_metadata_to_dict_basic(self):
        """Test converting metadata to dictionary."""
        metadata = VectorMetadata(
            text="Test text",
            type="summary",
            timestamp="2024-01-15T10:30:00Z",
            topics=["test"]
        )

        metadata_dict = metadata.to_dict()

        assert isinstance(metadata_dict, dict)
        assert metadata_dict["text"] == "Test text"
        assert metadata_dict["type"] == "summary"
        assert metadata_dict["topics"] == ["test"]

    def test_vector_metadata_to_dict_text_truncation(self):
        """Test text truncation in metadata dictionary."""
        long_text = "A" * 1500  # Text longer than 1000 chars
        metadata = VectorMetadata(
            text=long_text,
            type="full_conversation",
            timestamp="2024-01-15T10:30:00Z"
        )

        metadata_dict = metadata.to_dict()

        assert len(metadata_dict["text"]) == 1000
        assert metadata_dict["text"] == "A" * 1000

    def test_vector_metadata_to_dict_topics_limiting(self):
        """Test topics limiting in metadata dictionary."""
        many_topics = [f"topic_{i}" for i in range(10)]  # More than 5 topics
        metadata = VectorMetadata(
            text="Test",
            type="topic",
            timestamp="2024-01-15T10:30:00Z",
            topics=many_topics
        )

        metadata_dict = metadata.to_dict()

        assert len(metadata_dict["topics"]) == 5
        assert metadata_dict["topics"] == [f"topic_{i}" for i in range(5)]

    def test_vector_metadata_to_dict_none_values_removed(self):
        """Test that None values are removed from dictionary."""
        metadata = VectorMetadata(
            text="Test",
            type="topic",
            timestamp="2024-01-15T10:30:00Z",
            conversation_id=None,  # Should be removed
            user_id="user_123"     # Should be kept
        )

        metadata_dict = metadata.to_dict()

        assert "conversation_id" not in metadata_dict
        assert "user_id" in metadata_dict
        assert metadata_dict["user_id"] == "user_123"

class TestConversationDocument:
    """Test ConversationDocument dataclass."""

    def test_conversation_document_creation_basic(self):
        """Test creating document with basic fields."""
        doc = ConversationDocument(
            id="test_doc_1",
            text="This is a test conversation"
        )

        assert doc.id == "test_doc_1"
        assert doc.text == "This is a test conversation"
        assert doc.embedding is None
        assert doc.metadata is not None  # Should auto-initialize

    def test_conversation_document_with_metadata(self):
        """Test creating document with custom metadata."""
        metadata = VectorMetadata(
            text="Short text",
            type="summary",
            timestamp="2024-01-15T10:30:00Z"
        )

        doc = ConversationDocument(
            id="test_doc_2",
            text="Full conversation text",
            metadata=metadata
        )

        assert doc.metadata.type == "summary"
        assert doc.metadata.text == "Short text"

    def test_conversation_document_auto_metadata(self):
        """Test automatic metadata initialization."""
        doc = ConversationDocument(
            id="test_doc_3",
            text="Auto metadata test"
        )

        assert doc.metadata.text == "Auto metadata test"[:1000]
        assert doc.metadata.type == "unknown"
        assert doc.metadata.timestamp is not None

    def test_conversation_document_to_pinecone_vector_success(self):
        """Test converting document to Pinecone vector format."""
        doc = ConversationDocument(
            id="test_doc_4",
            text="Vector test",
            embedding=[0.1, 0.2, 0.3]
        )

        vector = doc.to_pinecone_vector()

        assert vector["id"] == "test_doc_4"
        assert vector["values"] == [0.1, 0.2, 0.3]
        assert isinstance(vector["metadata"], dict)

    def test_conversation_document_to_pinecone_vector_no_embedding(self):
        """Test converting document without embedding raises error."""
        doc = ConversationDocument(
            id="test_doc_5",
            text="No embedding test"
        )

        with pytest.raises(ValueError) as exc_info:
            doc.to_pinecone_vector()

        assert "Embedding must be set" in str(exc_info.value)

class TestIndexSchema:
    """Test IndexSchema class methods."""

    def test_create_index_spec_default(self):
        """Test creating index spec with default values."""
        spec = IndexSchema.create_index_spec("test-index")

        assert spec["name"] == "test-index"
        assert spec["dimension"] == IndexSchema.DIMENSION
        assert spec["metric"] == IndexSchema.METRIC
        assert spec["spec"]["serverless"]["cloud"] == IndexSchema.CLOUD
        assert spec["spec"]["serverless"]["region"] == IndexSchema.REGION

    def test_create_index_spec_custom_dimension(self):
        """Test creating index spec with custom dimension."""
        spec = IndexSchema.create_index_spec("test-index", dimension=768)

        assert spec["dimension"] == 768

    def test_validate_metadata_complete(self):
        """Test metadata validation with complete data."""
        metadata = {
            "text": "Test conversation",
            "type": "full_conversation",
            "timestamp": "2024-01-15T10:30:00Z",
            "message_count": 5,
            "has_bot": True,
            "has_human": False,
            "sentiment": "positive",
            "topics": ["support", "help"],
            "entity_count": 2,
            "conversation_id": "conv_123",
            "language": "en"
        }

        cleaned = IndexSchema.validate_metadata(metadata)

        assert cleaned["text"] == "Test conversation"
        assert cleaned["type"] == "full_conversation"
        assert cleaned["message_count"] == 5
        assert cleaned["has_bot"] is True
        assert cleaned["sentiment"] == "positive"
        assert cleaned["topics"] == ["support", "help"]

    def test_validate_metadata_text_truncation(self):
        """Test metadata validation truncates long text."""
        long_text = "A" * 1500
        metadata = {"text": long_text}

        cleaned = IndexSchema.validate_metadata(metadata)

        assert len(cleaned["text"]) == IndexSchema.MAX_TEXT_LENGTH
        assert cleaned["text"] == "A" * IndexSchema.MAX_TEXT_LENGTH

    def test_validate_metadata_topics_limiting(self):
        """Test metadata validation limits topics."""
        many_topics = [f"topic_{i}" for i in range(10)]
        metadata = {"topics": many_topics}

        cleaned = IndexSchema.validate_metadata(metadata)

        assert len(cleaned["topics"]) == IndexSchema.MAX_TOPICS

    def test_validate_metadata_sentiment_validation(self):
        """Test sentiment validation with valid/invalid values."""
        # Valid sentiment
        metadata = {"sentiment": "positive"}
        cleaned = IndexSchema.validate_metadata(metadata)
        assert cleaned["sentiment"] == "positive"

        # Invalid sentiment should default to neutral
        metadata = {"sentiment": "invalid_sentiment"}
        cleaned = IndexSchema.validate_metadata(metadata)
        assert cleaned["sentiment"] == "neutral"

        # Case insensitive
        metadata = {"sentiment": "NEGATIVE"}
        cleaned = IndexSchema.validate_metadata(metadata)
        assert cleaned["sentiment"] == "negative"

    def test_validate_metadata_numeric_validation(self):
        """Test numeric field validation."""
        metadata = {
            "message_count": -5,  # Should be set to 0
            "entity_count": "10"  # String should be converted to int
        }

        cleaned = IndexSchema.validate_metadata(metadata)

        assert cleaned["message_count"] == 0  # Negative corrected
        assert cleaned["entity_count"] == 10  # String converted

    def test_validate_metadata_boolean_validation(self):
        """Test boolean field validation."""
        metadata = {
            "has_bot": "true",  # String should be converted to bool
            "has_human": 0      # Falsy should be False
        }

        cleaned = IndexSchema.validate_metadata(metadata)

        assert cleaned["has_bot"] is True
        assert cleaned["has_human"] is False

    def test_validate_metadata_default_values(self):
        """Test metadata validation with missing fields uses defaults."""
        metadata = {}

        cleaned = IndexSchema.validate_metadata(metadata)

        assert cleaned["text"] == ""
        assert cleaned["type"] == "unknown"
        assert cleaned["message_count"] == 0
        assert cleaned["has_bot"] is False
        assert cleaned["sentiment"] == "neutral"
        assert cleaned["topics"] == []
        assert cleaned["language"] == "en"

    def test_get_filter_examples(self):
        """Test getting filter examples."""
        examples = IndexSchema.get_filter_examples()

        assert isinstance(examples, dict)
        assert "bot_conversations" in examples
        assert "positive_sentiment" in examples
        assert "recent_conversations" in examples

        # Test structure of a specific example
        bot_filter = examples["bot_conversations"]
        assert "has_bot" in bot_filter
        assert bot_filter["has_bot"]["$eq"] is True

class TestUtilityFunctions:
    """Test utility functions."""

    def test_create_conversation_id(self):
        """Test conversation ID creation."""
        text_hash = "abc123"
        timestamp = "2024-01-15T10:30:00Z"

        conv_id = create_conversation_id(text_hash, timestamp)

        assert conv_id.startswith("conv_")
        assert len(conv_id) == 17  # "conv_" + 12 chars hash

    def test_create_topic_id(self):
        """Test topic ID creation."""
        topic = "login_support"
        conversation_id = "conv_123456789012"

        topic_id = create_topic_id(topic, conversation_id)

        assert topic_id.startswith("topic_")
        assert len(topic_id) == 18  # "topic_" + 12 chars hash

    def test_create_summary_id(self):
        """Test summary ID creation."""
        summary_hash = "def456"
        conversation_id = "conv_123456789012"

        summary_id = create_summary_id(summary_hash, conversation_id)

        assert summary_id.startswith("summary_")
        assert len(summary_id) == 20  # "summary_" + 12 chars hash

    def test_validate_vector_id_valid(self):
        """Test vector ID validation with valid IDs."""
        valid_ids = [
            "conv_123456789012",
            "topic_abcdef123456",
            "summary_xyz789012345",
            "test-id_123",
            "simple123"
        ]

        for vid in valid_ids:
            assert validate_vector_id(vid) is True

    def test_validate_vector_id_invalid(self):
        """Test vector ID validation with invalid IDs."""
        invalid_ids = [
            "",                    # Empty
            "A" * 600,            # Too long
            "invalid@id",         # Invalid characters
            "space id",           # Contains space
            "special!chars",      # Special characters
            None                  # None value
        ]

        for vid in invalid_ids:
            assert validate_vector_id(vid) is False

    def test_id_uniqueness(self):
        """Test that generated IDs are unique."""
        # Generate multiple IDs with same inputs
        text_hash = "same_hash"
        timestamp1 = "2024-01-15T10:30:00Z"
        timestamp2 = "2024-01-15T10:30:01Z"

        id1 = create_conversation_id(text_hash, timestamp1)
        id2 = create_conversation_id(text_hash, timestamp2)

        assert id1 != id2  # Should be different due to different timestamps

if __name__ == "__main__":
    pytest.main([__file__, "-v"])