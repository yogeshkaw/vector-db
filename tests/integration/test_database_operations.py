#!/usr/bin/env python3
"""
Integration tests for database operations
Tests the complete flow from conversation ingestion to search
"""

import pytest
import os
import sys
import time
import json
from unittest.mock import patch, Mock

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from src import Config, ConversationIngestionPipeline, PineconeClient, AzureOpenAIClient

@pytest.mark.integration
class TestDatabaseIntegration:
    """Integration tests for database operations with real or mocked services."""

    def setup_method(self):
        """Setup for each test."""
        self.config = Config()

    def test_complete_ingestion_pipeline_mocked(self):
        """Test complete ingestion pipeline with mocked services."""
        # Mock Azure OpenAI responses
        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            # Mock embedding response
            mock_embedding_response = Mock()
            mock_embedding_response.data = [
                Mock(embedding=[0.1] * 1536),  # Full conversation
                Mock(embedding=[0.2] * 1536),  # Topic 1
                Mock(embedding=[0.3] * 1536),  # Topic 2
                Mock(embedding=[0.4] * 1536)   # Summary
            ]
            mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

            # Mock chat response for conversation analysis
            mock_chat_response = Mock()
            mock_chat_response.choices = [Mock(message=Mock(
                content=json.dumps({
                    "topics": ["customer_support", "account_help", "login_issue"],
                    "questions": ["How do I reset my password?", "Why can't I log in?"],
                    "solutions": ["Check caps lock", "Use password reset"],
                    "sentiment": "frustrated",
                    "entities": {
                        "names": ["John"],
                        "dates": ["today"],
                        "products": ["account"],
                        "other": ["password"]
                    },
                    "summary": "User having trouble logging in due to password issues"
                })
            ))]
            mock_azure_openai.return_value.chat.completions.create.return_value = mock_chat_response

            # Mock Pinecone responses
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                mock_pinecone.return_value.list_indexes.return_value = []
                mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})
                mock_index = Mock()
                mock_pinecone.return_value.Index.return_value = mock_index

                # Mock search results
                mock_search_results = Mock()
                mock_search_results.matches = [
                    Mock(id="conv_123", score=0.95, metadata={"text": "User login issue", "type": "full_conversation"}),
                    Mock(id="topic_456", score=0.88, metadata={"text": "Password reset help", "type": "topic"})
                ]
                mock_index.query.return_value = mock_search_results

                # Test the complete pipeline
                pipeline = ConversationIngestionPipeline(self.config)

                # Setup index
                assert pipeline.setup_index() is True

                # Test conversation data
                test_conversation = {
                    "id": "test_conv_001",
                    "timestamp": "2024-01-15T10:30:00Z",
                    "messages": [
                        {
                            "speaker": "user",
                            "content": "Hi, I can't log into my account. It says my password is wrong.",
                            "timestamp": "2024-01-15T10:30:00Z"
                        },
                        {
                            "speaker": "bot",
                            "content": "I can help you with login issues. First, please check if caps lock is on.",
                            "timestamp": "2024-01-15T10:30:15Z"
                        },
                        {
                            "speaker": "user",
                            "content": "That worked! Thank you so much!",
                            "timestamp": "2024-01-15T10:30:30Z"
                        }
                    ]
                }

                # Process single conversation
                vector_ids = pipeline.process_single_conversation(test_conversation)

                assert vector_ids is not None
                assert len(vector_ids) > 0

                # Verify Azure OpenAI was called for embeddings and analysis
                mock_azure_openai.return_value.embeddings.create.assert_called()
                mock_azure_openai.return_value.chat.completions.create.assert_called()

                # Verify Pinecone upsert was called
                mock_index.upsert.assert_called()

                # Test search functionality
                search_results = pipeline.search_conversations("login problems", top_k=3)

                assert len(search_results) == 2
                assert search_results[0]["score"] == 0.95
                assert "login" in search_results[0]["text"].lower()

                # Verify search was called with correct parameters
                mock_index.query.assert_called()

    def test_batch_processing_mocked(self):
        """Test batch processing of multiple conversations."""
        conversations = [
            {
                "id": "conv_001",
                "messages": [
                    {"speaker": "user", "content": "I need help with billing"},
                    {"speaker": "bot", "content": "I can help with billing questions"}
                ]
            },
            {
                "id": "conv_002",
                "messages": [
                    {"speaker": "user", "content": "How do I cancel my subscription?"},
                    {"speaker": "bot", "content": "You can cancel in account settings"}
                ]
            },
            {
                "id": "conv_003",
                "messages": [
                    {"speaker": "user", "content": "Is there a mobile app?"},
                    {"speaker": "bot", "content": "Yes, we have iOS and Android apps"}
                ]
            }
        ]

        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                # Setup mocks
                mock_embedding_response = Mock()
                mock_embedding_response.data = [Mock(embedding=[0.1] * 1536)]
                mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

                mock_chat_response = Mock()
                mock_chat_response.choices = [Mock(message=Mock(
                    content='{"topics": ["billing"], "sentiment": "neutral", "summary": "Billing question"}'
                ))]
                mock_azure_openai.return_value.chat.completions.create.return_value = mock_chat_response

                mock_pinecone.return_value.list_indexes.return_value = []
                mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})
                mock_index = Mock()
                mock_pinecone.return_value.Index.return_value = mock_index

                # Test batch processing
                pipeline = ConversationIngestionPipeline(self.config)
                pipeline.setup_index()

                vector_ids = pipeline.process_conversations_batch(conversations)

                assert len(vector_ids) > 0
                # Should have processed all 3 conversations
                assert mock_azure_openai.return_value.embeddings.create.call_count >= 3
                assert mock_index.upsert.call_count >= 3

    def test_error_handling_during_ingestion(self):
        """Test error handling during ingestion process."""
        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                # Mock Azure OpenAI to fail
                mock_azure_openai.return_value.embeddings.create.side_effect = Exception("API Rate limit exceeded")

                mock_pinecone.return_value.list_indexes.return_value = []
                mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})

                pipeline = ConversationIngestionPipeline(self.config)
                pipeline.setup_index()

                test_conversation = {
                    "messages": [{"speaker": "user", "content": "test"}]
                }

                # Should handle error gracefully
                vector_ids = pipeline.process_single_conversation(test_conversation)
                assert vector_ids is None

    def test_search_with_filters(self):
        """Test search functionality with metadata filters."""
        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                # Setup mocks
                mock_embedding_response = Mock()
                mock_embedding_response.data = [Mock(embedding=[0.1] * 1536)]
                mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

                mock_pinecone.return_value.list_indexes.return_value = [Mock(name='test-index')]
                mock_index = Mock()
                mock_pinecone.return_value.Index.return_value = mock_index

                # Mock filtered search results
                mock_search_results = Mock()
                mock_search_results.matches = [
                    Mock(
                        id="conv_positive_123",
                        score=0.92,
                        metadata={
                            "text": "Happy customer interaction",
                            "type": "full_conversation",
                            "sentiment": "positive",
                            "has_bot": True
                        }
                    )
                ]
                mock_index.query.return_value = mock_search_results

                pipeline = ConversationIngestionPipeline(self.config)

                # Test search with sentiment filter
                results = pipeline.search_conversations(
                    "customer support",
                    top_k=5,
                    filter={"sentiment": {"$eq": "positive"}}
                )

                assert len(results) == 1
                assert results[0]["metadata"]["sentiment"] == "positive"

                # Verify filter was passed to Pinecone query
                mock_index.query.assert_called_with(
                    vector=[0.1] * 1536,
                    top_k=5,
                    include_metadata=True,
                    filter={"sentiment": {"$eq": "positive"}}
                )

    @pytest.mark.skip(reason="Requires real API credentials")
    def test_real_api_connection(self):
        """Test with real API connections (skipped by default)."""
        # This test would run with real credentials if available
        config = Config()

        if not config.validate():
            pytest.skip("Real API credentials not configured")

        pipeline = ConversationIngestionPipeline(config)

        # Test Azure OpenAI connection
        try:
            embeddings = pipeline.openai_client.generate_embeddings(["test connection"])
            assert len(embeddings) == 1
            assert len(embeddings[0]) > 0
        except Exception as e:
            pytest.fail(f"Azure OpenAI connection failed: {e}")

        # Test Pinecone connection (just connection, don't modify index)
        try:
            stats = pipeline.pinecone_client.get_index_stats()
            # If we get here without exception, connection works
            assert isinstance(stats, dict)
        except Exception as e:
            pytest.fail(f"Pinecone connection failed: {e}")

class TestDatabasePerformance:
    """Performance tests for database operations."""

    def test_large_batch_processing_performance(self):
        """Test performance with larger batches."""
        # Generate test data
        large_conversations = []
        for i in range(50):  # 50 conversations
            conv = {
                "id": f"perf_test_{i}",
                "messages": [
                    {"speaker": "user", "content": f"Test message {i} from user"},
                    {"speaker": "bot", "content": f"Test response {i} from bot"}
                ]
            }
            large_conversations.append(conv)

        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                # Setup fast mocks
                mock_embedding_response = Mock()
                mock_embedding_response.data = [Mock(embedding=[0.1] * 1536)]
                mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

                mock_chat_response = Mock()
                mock_chat_response.choices = [Mock(message=Mock(
                    content='{"topics": ["test"], "sentiment": "neutral", "summary": "test"}'
                ))]
                mock_azure_openai.return_value.chat.completions.create.return_value = mock_chat_response

                mock_pinecone.return_value.list_indexes.return_value = []
                mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})
                mock_index = Mock()
                mock_pinecone.return_value.Index.return_value = mock_index

                # Measure processing time
                pipeline = ConversationIngestionPipeline(Config())
                pipeline.setup_index()

                start_time = time.time()
                vector_ids = pipeline.process_conversations_batch(large_conversations)
                end_time = time.time()

                processing_time = end_time - start_time

                # Performance assertions
                assert len(vector_ids) > 0
                assert processing_time < 30  # Should complete in under 30 seconds

                # Should have reasonable call patterns
                embedding_calls = mock_azure_openai.return_value.embeddings.create.call_count
                assert embedding_calls >= 50  # At least one per conversation

    def test_search_response_time(self):
        """Test search response time."""
        with patch('src.azure_openai_client.AzureOpenAI') as mock_azure_openai:
            with patch('src.pinecone_client.Pinecone') as mock_pinecone:
                # Setup fast mocks
                mock_embedding_response = Mock()
                mock_embedding_response.data = [Mock(embedding=[0.1] * 1536)]
                mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

                mock_pinecone.return_value.list_indexes.return_value = [Mock(name='test')]
                mock_index = Mock()
                mock_search_results = Mock()
                mock_search_results.matches = [
                    Mock(id="fast_result", score=0.9, metadata={"text": "fast", "type": "topic"})
                ]
                mock_index.query.return_value = mock_search_results
                mock_pinecone.return_value.Index.return_value = mock_index

                pipeline = ConversationIngestionPipeline(Config())

                # Measure search time
                start_time = time.time()
                results = pipeline.search_conversations("test query", top_k=10)
                end_time = time.time()

                search_time = end_time - start_time

                # Performance assertions
                assert len(results) > 0
                assert search_time < 2.0  # Should complete in under 2 seconds

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])