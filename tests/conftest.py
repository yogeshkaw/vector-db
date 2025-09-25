#!/usr/bin/env python3
"""
Pytest configuration and fixtures
Shared test setup and utilities
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch
from typing import Dict, Any, List

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src import Config, AzureOpenAIClient, PineconeClient, ConversationIngestionPipeline
from tests.fixtures.test_data import TEST_CONFIG, MOCK_EMBEDDINGS, get_sample_conversation

@pytest.fixture(scope="session")
def test_config():
    """Provide test configuration."""
    config = Mock()
    for key, value in TEST_CONFIG.items():
        setattr(config, key, value)
    config.validate = Mock(return_value=True)
    config.get_missing_fields = Mock(return_value=[])
    return config

@pytest.fixture(scope="function")
def mock_azure_openai():
    """Mock Azure OpenAI client with standard responses."""
    with patch('src.azure_openai_client.AzureOpenAI') as mock_client:
        # Mock embedding response
        mock_embedding_response = Mock()
        mock_embedding_response.data = [Mock(embedding=MOCK_EMBEDDINGS["generic_response"])]
        mock_client.return_value.embeddings.create.return_value = mock_embedding_response

        # Mock chat completion response
        mock_chat_response = Mock()
        mock_chat_response.choices = [Mock(message=Mock(
            content='{"topics": ["test"], "sentiment": "neutral", "summary": "Test conversation"}'
        ))]
        mock_client.return_value.chat.completions.create.return_value = mock_chat_response

        yield mock_client

@pytest.fixture(scope="function")
def mock_pinecone():
    """Mock Pinecone client with standard responses."""
    with patch('src.pinecone_client.Pinecone') as mock_client:
        # Mock index list (empty by default)
        mock_client.return_value.list_indexes.return_value = []

        # Mock index creation
        mock_client.return_value.describe_index.return_value = Mock(status={'ready': True})

        # Mock index operations
        mock_index = Mock()
        mock_client.return_value.Index.return_value = mock_index

        # Mock search results
        mock_search_results = Mock()
        mock_search_results.matches = []
        mock_index.query.return_value = mock_search_results

        # Mock stats
        mock_stats = {
            'total_vector_count': 0,
            'index_fullness': 0.0,
            'namespaces': {}
        }
        mock_index.describe_index_stats.return_value = Mock(**mock_stats)

        yield mock_client

@pytest.fixture(scope="function")
def azure_openai_client(test_config, mock_azure_openai):
    """Provide mocked Azure OpenAI client instance."""
    return AzureOpenAIClient(test_config)

@pytest.fixture(scope="function")
def pinecone_client(test_config, mock_pinecone):
    """Provide mocked Pinecone client instance."""
    return PineconeClient(test_config)

@pytest.fixture(scope="function")
def ingestion_pipeline(test_config, mock_azure_openai, mock_pinecone):
    """Provide mocked ingestion pipeline instance."""
    return ConversationIngestionPipeline(test_config)

@pytest.fixture(scope="function")
def sample_conversations():
    """Provide sample conversation data."""
    return {
        "standard": get_sample_conversation("standard_format"),
        "role_format": get_sample_conversation("role_format"),
        "minimal": get_sample_conversation("minimal_format"),
        "complex": get_sample_conversation("complex_conversation")
    }

@pytest.fixture(scope="function")
def mock_embeddings():
    """Provide mock embedding vectors."""
    return MOCK_EMBEDDINGS

@pytest.fixture(scope="function")
def temp_test_file(tmp_path):
    """Create a temporary test file."""
    def _create_file(content: Dict[str, Any], filename: str = "test_data.json"):
        import json
        file_path = tmp_path / filename
        with open(file_path, 'w') as f:
            json.dump(content, f)
        return str(file_path)
    return _create_file

@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment variables."""
    original_env = os.environ.copy()

    # Set test environment variables
    test_env = {
        'TESTING': 'true',
        'AZURE_OPENAI_API_KEY': 'test_key',
        'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
        'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
        'PINECONE_API_KEY': 'test_pinecone_key',
        'PINECONE_INDEX_NAME': 'test-index'
    }

    os.environ.update(test_env)

    yield

    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)

@pytest.fixture(scope="function")
def mock_successful_upsert(mock_pinecone):
    """Mock successful vector upsert operations."""
    mock_index = mock_pinecone.return_value.Index.return_value
    mock_index.upsert.return_value = Mock(upserted_count=1)
    return mock_index

@pytest.fixture(scope="function")
def mock_search_results(mock_pinecone):
    """Mock search results with configurable data."""
    def _configure_results(results: List[Dict[str, Any]]):
        mock_matches = []
        for result in results:
            mock_match = Mock()
            mock_match.id = result.get('id', 'test_id')
            mock_match.score = result.get('score', 0.9)
            mock_match.metadata = result.get('metadata', {})
            mock_matches.append(mock_match)

        mock_search_results = Mock()
        mock_search_results.matches = mock_matches

        mock_index = mock_pinecone.return_value.Index.return_value
        mock_index.query.return_value = mock_search_results

        return mock_index

    return _configure_results

@pytest.fixture(scope="function")
def mock_api_errors():
    """Provide utilities for mocking API errors."""
    class MockAPIErrors:
        @staticmethod
        def azure_openai_rate_limit(mock_client):
            mock_client.return_value.embeddings.create.side_effect = Exception("Rate limit exceeded")

        @staticmethod
        def azure_openai_auth_error(mock_client):
            mock_client.return_value.embeddings.create.side_effect = Exception("Authentication failed")

        @staticmethod
        def pinecone_connection_error(mock_client):
            mock_client.side_effect = Exception("Connection failed")

        @staticmethod
        def pinecone_index_not_found(mock_client):
            mock_client.return_value.Index.side_effect = Exception("Index not found")

    return MockAPIErrors()

# Custom pytest markers
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests for individual components")
    config.addinivalue_line("markers", "integration: Integration tests with external services")
    config.addinivalue_line("markers", "slow: Tests that take longer to run")
    config.addinivalue_line("markers", "connection: Tests that require API connections")
    config.addinivalue_line("markers", "mock: Tests that use mocked services")
    config.addinivalue_line("markers", "performance: Performance and benchmarking tests")

# Test collection modifiers
def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers and skip conditions."""

    # Mark tests based on their location
    for item in items:
        # Add markers based on test file location
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)

        # Add markers based on test names
        if "connection" in item.name:
            item.add_marker(pytest.mark.connection)
        if "performance" in item.name or "perf" in item.name:
            item.add_marker(pytest.mark.performance)
            item.add_marker(pytest.mark.slow)
        if "mock" in item.name:
            item.add_marker(pytest.mark.mock)

    # Skip integration tests if no API credentials are available
    skip_integration = pytest.mark.skip(reason="Integration tests require API credentials")

    for item in items:
        if "integration" in item.keywords:
            # Check if we should skip integration tests
            config_obj = Config()
            if not config_obj.validate() and not item.get_closest_marker("mock"):
                item.add_marker(skip_integration)

# Cleanup fixtures
@pytest.fixture(scope="session", autouse=True)
def cleanup_test_artifacts():
    """Clean up test artifacts after test session."""
    yield

    # Clean up any test files or resources
    import shutil
    test_dirs_to_clean = ['htmlcov', '.pytest_cache', '__pycache__']

    for dir_name in test_dirs_to_clean:
        if os.path.exists(dir_name):
            try:
                shutil.rmtree(dir_name)
            except OSError:
                pass  # Ignore errors during cleanup