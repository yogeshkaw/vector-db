#!/usr/bin/env python3
"""
Connection testing suite
Tests connections to Azure OpenAI and Pinecone services
"""

import pytest
import os
import sys
import time
from unittest.mock import Mock, patch, MagicMock

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src import Config, AzureOpenAIClient, PineconeClient, ConversationIngestionPipeline

class TestConnectionValidation:
    """Test connection validation and setup."""

    def test_config_validation_with_valid_env(self):
        """Test config validation with all required fields."""
        with patch.dict(os.environ, {
            'AZURE_OPENAI_API_KEY': 'test_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }):
            config = Config()
            assert config.validate() == True

    def test_config_validation_missing_fields(self):
        """Test config validation with missing fields."""
        with patch.dict(os.environ, {
            'AZURE_OPENAI_API_KEY': 'test_key',
            # Missing other required fields
        }, clear=True):
            config = Config()
            assert config.validate() == False
            missing = config.get_missing_fields()
            assert 'AZURE_OPENAI_ENDPOINT' in missing
            assert 'AZURE_OPENAI_DEPLOYMENT_NAME' in missing
            assert 'PINECONE_API_KEY' in missing

    def test_config_partial_validation(self):
        """Test config with some missing optional fields."""
        with patch.dict(os.environ, {
            'AZURE_OPENAI_API_KEY': 'test_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key',
            # Optional fields not set
        }, clear=True):
            config = Config()
            assert config.validate() == True
            assert config.azure_openai_version == '2024-02-01'  # Default value
            assert config.pinecone_index_name == 'conversation-vectors'  # Default value

class TestAzureOpenAIConnection:
    """Test Azure OpenAI service connection and functionality."""

    def setup_method(self):
        """Setup test configuration."""
        self.config = Mock()
        self.config.azure_openai_api_key = 'test_key'
        self.config.azure_openai_endpoint = 'https://test.openai.azure.com/'
        self.config.azure_openai_deployment = 'test_deployment'
        self.config.azure_openai_version = '2024-02-01'

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_azure_openai_client_initialization(self, mock_azure_openai):
        """Test Azure OpenAI client initialization."""
        client = AzureOpenAIClient(self.config)

        mock_azure_openai.assert_called_once_with(
            api_key=self.config.azure_openai_api_key,
            api_version=self.config.azure_openai_version,
            azure_endpoint=self.config.azure_openai_endpoint
        )

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_generate_embeddings_success(self, mock_azure_openai):
        """Test successful embedding generation."""
        # Mock response
        mock_response = Mock()
        mock_response.data = [Mock(embedding=[0.1, 0.2, 0.3])]
        mock_azure_openai.return_value.embeddings.create.return_value = mock_response

        client = AzureOpenAIClient(self.config)
        embeddings = client.generate_embeddings(['test text'])

        assert len(embeddings) == 1
        assert embeddings[0] == [0.1, 0.2, 0.3]

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_generate_embeddings_failure(self, mock_azure_openai):
        """Test embedding generation failure."""
        mock_azure_openai.return_value.embeddings.create.side_effect = Exception("API Error")

        client = AzureOpenAIClient(self.config)
        with pytest.raises(Exception):
            client.generate_embeddings(['test text'])

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_extract_conversation_info_success(self, mock_azure_openai):
        """Test successful conversation analysis."""
        # Mock response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='{"topics": ["test"], "sentiment": "positive"}'))]
        mock_azure_openai.return_value.chat.completions.create.return_value = mock_response

        client = AzureOpenAIClient(self.config)
        result = client.extract_conversation_info('test conversation')

        assert 'topics' in result
        assert result['topics'] == ['test']
        assert result['sentiment'] == 'positive'

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_extract_conversation_info_invalid_json(self, mock_azure_openai):
        """Test conversation analysis with invalid JSON response."""
        # Mock response with invalid JSON
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='invalid json'))]
        mock_azure_openai.return_value.chat.completions.create.return_value = mock_response

        client = AzureOpenAIClient(self.config)
        result = client.extract_conversation_info('test conversation')

        assert 'error' in result
        assert 'Failed to parse LLM response' in result['error']

class TestPineconeConnection:
    """Test Pinecone service connection and functionality."""

    def setup_method(self):
        """Setup test configuration."""
        self.config = Mock()
        self.config.pinecone_api_key = 'test_key'
        self.config.pinecone_index_name = 'test-index'

    @patch('src.pinecone_client.Pinecone')
    def test_pinecone_client_initialization(self, mock_pinecone):
        """Test Pinecone client initialization."""
        client = PineconeClient(self.config)

        mock_pinecone.assert_called_once_with(api_key=self.config.pinecone_api_key)

    @patch('src.pinecone_client.Pinecone')
    def test_create_index_new(self, mock_pinecone):
        """Test creating a new index."""
        # Mock existing indexes (empty)
        mock_pinecone.return_value.list_indexes.return_value = []
        mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})

        client = PineconeClient(self.config)
        result = client.create_index(dimension=1536)

        assert result == True
        mock_pinecone.return_value.create_index.assert_called_once()

    @patch('src.pinecone_client.Pinecone')
    def test_create_index_exists(self, mock_pinecone):
        """Test creating an index that already exists."""
        # Mock existing index
        mock_index = Mock(name='test-index')
        mock_pinecone.return_value.list_indexes.return_value = [mock_index]

        client = PineconeClient(self.config)
        result = client.create_index(dimension=1536)

        assert result == True
        mock_pinecone.return_value.create_index.assert_not_called()

    @patch('src.pinecone_client.Pinecone')
    def test_upsert_vectors_success(self, mock_pinecone):
        """Test successful vector upload."""
        mock_index = Mock()
        mock_pinecone.return_value.Index.return_value = mock_index

        client = PineconeClient(self.config)
        client.index = mock_index

        vectors = [
            {"id": "test1", "values": [0.1, 0.2], "metadata": {"text": "test"}}
        ]
        result = client.upsert_vectors(vectors)

        assert result == True
        mock_index.upsert.assert_called_once_with(vectors=vectors)

    @patch('src.pinecone_client.Pinecone')
    def test_search_vectors_success(self, mock_pinecone):
        """Test successful vector search."""
        mock_match = Mock(id="test1", score=0.95, metadata={"text": "test"})
        mock_result = Mock(matches=[mock_match])
        mock_index = Mock()
        mock_index.query.return_value = mock_result
        mock_pinecone.return_value.Index.return_value = mock_index

        client = PineconeClient(self.config)
        client.index = mock_index

        results = client.search([0.1, 0.2], top_k=5)

        assert len(results) == 1
        assert results[0].id == "test1"
        assert results[0].score == 0.95

class TestConnectionIntegration:
    """Integration tests for connection functionality."""

    def setup_method(self):
        """Setup for integration tests."""
        self.config = Mock()
        self.config.azure_openai_api_key = 'test_key'
        self.config.azure_openai_endpoint = 'https://test.openai.azure.com/'
        self.config.azure_openai_deployment = 'test_deployment'
        self.config.azure_openai_version = '2024-02-01'
        self.config.pinecone_api_key = 'test_pinecone_key'
        self.config.pinecone_index_name = 'test-index'

    @patch('src.pinecone_client.Pinecone')
    @patch('src.azure_openai_client.AzureOpenAI')
    def test_end_to_end_ingestion_pipeline(self, mock_azure_openai, mock_pinecone):
        """Test complete ingestion pipeline."""
        # Mock Azure OpenAI responses
        mock_embedding_response = Mock()
        mock_embedding_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_azure_openai.return_value.embeddings.create.return_value = mock_embedding_response

        mock_chat_response = Mock()
        mock_chat_response.choices = [Mock(message=Mock(
            content='{"topics": ["test"], "sentiment": "positive", "summary": "test summary"}'
        ))]
        mock_azure_openai.return_value.chat.completions.create.return_value = mock_chat_response

        # Mock Pinecone responses
        mock_pinecone.return_value.list_indexes.return_value = []
        mock_pinecone.return_value.describe_index.return_value = Mock(status={'ready': True})
        mock_index = Mock()
        mock_pinecone.return_value.Index.return_value = mock_index

        # Test pipeline
        pipeline = ConversationIngestionPipeline(self.config)

        test_conversation = {
            "id": "test_conv",
            "messages": [
                {"speaker": "user", "content": "Hello"},
                {"speaker": "bot", "content": "Hi there!"}
            ]
        }

        result = pipeline.process_single_conversation(test_conversation)

        assert result is not None
        assert len(result) > 0  # Should return vector IDs

    def test_connection_validation_real_config(self):
        """Test connection validation with real configuration."""
        # This test uses actual environment variables if available
        config = Config()

        if not config.validate():
            pytest.skip("Real configuration not available")

        # Test Azure OpenAI connection
        try:
            client = AzureOpenAIClient(config)
            embeddings = client.generate_embeddings(["test connection"])
            assert len(embeddings) == 1
            assert len(embeddings[0]) > 0
        except Exception as e:
            pytest.skip(f"Azure OpenAI not available: {e}")

        # Test Pinecone connection
        try:
            pinecone_client = PineconeClient(config)
            # Just test connection, don't create index in tests
            assert pinecone_client.pc is not None
        except Exception as e:
            pytest.skip(f"Pinecone not available: {e}")

class TestConnectionRecovery:
    """Test connection recovery and error handling."""

    def setup_method(self):
        """Setup test configuration."""
        self.config = Mock()
        self.config.azure_openai_api_key = 'test_key'
        self.config.azure_openai_endpoint = 'https://test.openai.azure.com/'
        self.config.azure_openai_deployment = 'test_deployment'
        self.config.azure_openai_version = '2024-02-01'
        self.config.pinecone_api_key = 'test_key'
        self.config.pinecone_index_name = 'test-index'

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_azure_openai_timeout_handling(self, mock_azure_openai):
        """Test handling of Azure OpenAI timeouts."""
        mock_azure_openai.return_value.embeddings.create.side_effect = Exception("Timeout")

        client = AzureOpenAIClient(self.config)

        with pytest.raises(Exception) as exc_info:
            client.generate_embeddings(['test'])

        assert "Timeout" in str(exc_info.value)

    @patch('src.pinecone_client.Pinecone')
    def test_pinecone_connection_failure(self, mock_pinecone):
        """Test handling of Pinecone connection failures."""
        mock_pinecone.side_effect = Exception("Connection failed")

        with pytest.raises(Exception):
            PineconeClient(self.config)

    @patch('src.azure_openai_client.AzureOpenAI')
    def test_rate_limit_handling(self, mock_azure_openai):
        """Test handling of rate limits."""
        mock_azure_openai.return_value.embeddings.create.side_effect = Exception("Rate limit exceeded")

        client = AzureOpenAIClient(self.config)

        with pytest.raises(Exception) as exc_info:
            client.generate_embeddings(['test'])

        assert "Rate limit" in str(exc_info.value)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])