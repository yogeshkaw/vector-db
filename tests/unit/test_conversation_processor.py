#!/usr/bin/env python3
"""
Unit tests for conversation processor module
"""

import pytest
import json
import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from src.conversation_processor import ConversationProcessor

class TestConversationProcessor:
    """Test conversation processing functionality."""

    def setup_method(self):
        """Setup test processor."""
        self.processor = ConversationProcessor()

    def test_extract_conversation_text_standard_format(self):
        """Test extracting text from standard message format."""
        conversation_json = {
            "messages": [
                {
                    "speaker": "user",
                    "content": "Hello, I need help",
                    "timestamp": "2024-01-15T10:30:00Z"
                },
                {
                    "speaker": "bot",
                    "content": "I'm here to help!",
                    "timestamp": "2024-01-15T10:30:15Z"
                }
            ]
        }

        text = self.processor.extract_conversation_text(conversation_json)

        expected_lines = [
            "[2024-01-15T10:30:00Z] user: Hello, I need help",
            "[2024-01-15T10:30:15Z] bot: I'm here to help!"
        ]
        expected_text = "\n".join(expected_lines)

        assert text == expected_text

    def test_extract_conversation_text_without_timestamps(self):
        """Test extracting text from messages without timestamps."""
        conversation_json = {
            "messages": [
                {
                    "speaker": "user",
                    "content": "Hello"
                },
                {
                    "speaker": "bot",
                    "content": "Hi there!"
                }
            ]
        }

        text = self.processor.extract_conversation_text(conversation_json)

        expected_lines = [
            "user: Hello",
            "bot: Hi there!"
        ]
        expected_text = "\n".join(expected_lines)

        assert text == expected_text

    def test_extract_conversation_text_alternate_field_names(self):
        """Test extracting text with alternate field names."""
        conversation_json = {
            "messages": [
                {
                    "role": "user",
                    "message": "Hello",
                    "time": "10:30"
                },
                {
                    "from": "assistant",
                    "text": "Hi!",
                    "timestamp": "10:31"
                }
            ]
        }

        text = self.processor.extract_conversation_text(conversation_json)

        assert "user: Hello" in text
        assert "assistant: Hi!" in text
        assert "[10:30]" in text
        assert "[10:31]" in text

    def test_extract_conversation_text_direct_list(self):
        """Test extracting text from direct message list."""
        conversation_json = [
            {
                "speaker": "user",
                "content": "Question 1"
            },
            {
                "speaker": "bot",
                "content": "Answer 1"
            }
        ]

        text = self.processor.extract_conversation_text(conversation_json)

        assert "user: Question 1" in text
        assert "bot: Answer 1" in text

    def test_extract_conversation_text_conversation_wrapper(self):
        """Test extracting text with conversation wrapper."""
        conversation_json = {
            "conversation": [
                {
                    "from": "human",
                    "text": "Help me"
                },
                {
                    "from": "ai",
                    "text": "Of course!"
                }
            ]
        }

        text = self.processor.extract_conversation_text(conversation_json)

        assert "human: Help me" in text
        assert "ai: Of course!" in text

    def test_extract_conversation_text_empty_messages(self):
        """Test extracting text from empty messages."""
        conversation_json = {"messages": []}

        text = self.processor.extract_conversation_text(conversation_json)

        assert text == ""

    def test_extract_conversation_text_malformed_data(self):
        """Test extracting text from malformed data."""
        conversation_json = {"invalid": "data"}

        text = self.processor.extract_conversation_text(conversation_json)

        # Should return string representation
        assert "invalid" in text
        assert "data" in text

    def test_create_metadata_basic(self):
        """Test creating basic metadata."""
        conversation_json = {
            "id": "conv_123",
            "messages": [
                {"speaker": "user", "content": "Hello"},
                {"speaker": "bot", "content": "Hi"},
                {"speaker": "user", "content": "Thanks"}
            ]
        }

        extracted_info = {
            "topics": ["greeting", "support"],
            "sentiment": "positive",
            "entities": {"names": ["John"], "dates": ["today"]}
        }

        metadata = self.processor.create_metadata(conversation_json, extracted_info)

        assert metadata["conversation_id"] == "conv_123"
        assert metadata["message_count"] == 3
        assert metadata["has_bot"] is True
        assert metadata["has_human"] is True
        assert metadata["topics"] == ["greeting", "support"]
        assert metadata["sentiment"] == "positive"
        assert metadata["entity_count"] == 2  # names + dates
        assert "timestamp" in metadata

    def test_create_metadata_speaker_detection(self):
        """Test speaker detection in metadata."""
        # Test bot detection
        conversation_json = {
            "messages": [
                {"speaker": "bot", "content": "Hello"},
                {"speaker": "assistant", "content": "Hi"}
            ]
        }

        metadata = self.processor.create_metadata(conversation_json, {})
        assert metadata["has_bot"] is True
        assert metadata["has_human"] is False

        # Test human detection
        conversation_json = {
            "messages": [
                {"speaker": "user", "content": "Hello"},
                {"speaker": "human", "content": "Hi"},
                {"speaker": "person", "content": "Thanks"}
            ]
        }

        metadata = self.processor.create_metadata(conversation_json, {})
        assert metadata["has_bot"] is False
        assert metadata["has_human"] is True

    def test_create_metadata_topic_limiting(self):
        """Test topic limiting in metadata."""
        conversation_json = {"messages": []}
        extracted_info = {
            "topics": ["topic1", "topic2", "topic3", "topic4", "topic5", "topic6", "topic7"]
        }

        metadata = self.processor.create_metadata(conversation_json, extracted_info)

        # Should limit to 5 topics
        assert len(metadata["topics"]) == 5
        assert metadata["topics"] == ["topic1", "topic2", "topic3", "topic4", "topic5"]

    def test_prepare_documents_for_indexing_full_conversation(self):
        """Test preparing documents with full conversation."""
        conversation_text = "user: Hello\nbot: Hi there!"
        extracted_info = {
            "topics": ["greeting"],
            "summary": "Brief greeting exchange"
        }
        metadata = {"message_count": 2, "sentiment": "positive"}

        documents = self.processor.prepare_documents_for_indexing(
            conversation_text, extracted_info, metadata
        )

        # Should have at least main conversation document
        assert len(documents) >= 1

        main_doc = documents[0]
        assert main_doc["type"] == "full_conversation"
        assert main_doc["text"] == conversation_text
        assert "id" in main_doc
        assert main_doc["metadata"]["message_count"] == 2

    def test_prepare_documents_for_indexing_with_topics(self):
        """Test preparing documents with topic extraction."""
        conversation_text = "user: I need help with login\nbot: I can help with that"
        extracted_info = {
            "topics": ["login", "authentication", "support"],
            "summary": "User needs login help"
        }
        metadata = {"message_count": 2}

        documents = self.processor.prepare_documents_for_indexing(
            conversation_text, extracted_info, metadata
        )

        # Should have main doc + topic docs (limited to 3) + summary doc
        assert len(documents) >= 4

        # Check topic documents
        topic_docs = [doc for doc in documents if doc["type"] == "topic"]
        assert len(topic_docs) == 3  # Limited to 3 topics

        for topic_doc in topic_docs:
            assert "Topic:" in topic_doc["text"]
            assert "topic" in topic_doc["metadata"]

    def test_prepare_documents_for_indexing_with_summary(self):
        """Test preparing documents with summary."""
        conversation_text = "Long conversation text here"
        extracted_info = {
            "summary": "This is a summary of the conversation"
        }
        metadata = {"message_count": 5}

        documents = self.processor.prepare_documents_for_indexing(
            conversation_text, extracted_info, metadata
        )

        # Should have main doc + summary doc
        summary_docs = [doc for doc in documents if doc["type"] == "summary"]
        assert len(summary_docs) == 1

        summary_doc = summary_docs[0]
        assert summary_doc["text"] == "This is a summary of the conversation"
        assert summary_doc["type"] == "summary"

    def test_prepare_documents_for_indexing_unique_ids(self):
        """Test that document IDs are unique."""
        conversation_text = "user: Hello\nbot: Hi"
        extracted_info = {
            "topics": ["greeting", "chat"],
            "summary": "Brief chat"
        }
        metadata = {"message_count": 2}

        documents = self.processor.prepare_documents_for_indexing(
            conversation_text, extracted_info, metadata
        )

        # Collect all IDs
        ids = [doc["id"] for doc in documents]

        # All IDs should be unique
        assert len(ids) == len(set(ids))

        # IDs should contain recognizable prefixes
        id_types = set()
        for doc_id in ids:
            if doc_id.startswith("conv_"):
                id_types.add("conversation")
            elif doc_id.startswith("topic_"):
                id_types.add("topic")
            elif doc_id.startswith("summary_"):
                id_types.add("summary")

        assert "conversation" in id_types

    def test_prepare_documents_metadata_inheritance(self):
        """Test that all documents inherit base metadata."""
        conversation_text = "test conversation"
        extracted_info = {"topics": ["test"], "summary": "test summary"}
        metadata = {
            "message_count": 1,
            "sentiment": "neutral",
            "conversation_id": "test_123"
        }

        documents = self.processor.prepare_documents_for_indexing(
            conversation_text, extracted_info, metadata
        )

        # All documents should inherit base metadata
        for doc in documents:
            assert doc["metadata"]["message_count"] == 1
            assert doc["metadata"]["sentiment"] == "neutral"
            assert doc["metadata"]["conversation_id"] == "test_123"

    def test_extract_conversation_text_string_messages(self):
        """Test handling of string messages in list."""
        conversation_json = [
            "First message",
            "Second message"
        ]

        text = self.processor.extract_conversation_text(conversation_json)

        assert "First message" in text
        assert "Second message" in text

    def test_extract_conversation_text_mixed_types(self):
        """Test handling of mixed message types."""
        conversation_json = {
            "messages": [
                {
                    "speaker": "user",
                    "content": "Hello"
                },
                "Raw string message",
                {
                    "role": "bot",
                    "text": "Response"
                }
            ]
        }

        text = self.processor.extract_conversation_text(conversation_json)

        assert "user: Hello" in text
        assert "Raw string message" in text
        assert "bot: Response" in text

if __name__ == "__main__":
    pytest.main([__file__, "-v"])