#!/usr/bin/env python3
"""
Unit tests for configuration module
"""

import pytest
import os
import sys
from unittest.mock import patch

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from src.config import Config

class TestConfig:
    """Test configuration loading and validation."""

    def test_config_initialization_with_defaults(self):
        """Test config initialization with default values."""
        with patch.dict(os.environ, {}, clear=True):
            config = Config()
            assert config.azure_openai_version == '2024-02-01'
            assert config.pinecone_index_name == 'conversation-vectors'

    def test_config_load_from_environment(self):
        """Test loading configuration from environment variables."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'AZURE_OPENAI_API_VERSION': '2023-12-01',
            'PINECONE_API_KEY': 'test_pinecone_key',
            'PINECONE_ENVIRONMENT': 'us-west1-gcp',
            'PINECONE_INDEX_NAME': 'custom-index'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()

            assert config.azure_openai_api_key == 'test_azure_key'
            assert config.azure_openai_endpoint == 'https://test.openai.azure.com/'
            assert config.azure_openai_deployment == 'test_deployment'
            assert config.azure_openai_version == '2023-12-01'
            assert config.pinecone_api_key == 'test_pinecone_key'
            assert config.pinecone_environment == 'us-west1-gcp'
            assert config.pinecone_index_name == 'custom-index'

    def test_validate_complete_config(self):
        """Test validation with complete configuration."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is True
            assert config.get_missing_fields() == []

    def test_validate_missing_azure_openai_key(self):
        """Test validation with missing Azure OpenAI key."""
        test_env = {
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is False
            missing = config.get_missing_fields()
            assert 'AZURE_OPENAI_API_KEY' in missing

    def test_validate_missing_azure_openai_endpoint(self):
        """Test validation with missing Azure OpenAI endpoint."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is False
            missing = config.get_missing_fields()
            assert 'AZURE_OPENAI_ENDPOINT' in missing

    def test_validate_missing_deployment_name(self):
        """Test validation with missing deployment name."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is False
            missing = config.get_missing_fields()
            assert 'AZURE_OPENAI_DEPLOYMENT_NAME' in missing

    def test_validate_missing_pinecone_key(self):
        """Test validation with missing Pinecone key."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is False
            missing = config.get_missing_fields()
            assert 'PINECONE_API_KEY' in missing

    def test_validate_multiple_missing_fields(self):
        """Test validation with multiple missing fields."""
        with patch.dict(os.environ, {}, clear=True):
            config = Config()
            assert config.validate() is False
            missing = config.get_missing_fields()

            expected_missing = [
                'AZURE_OPENAI_API_KEY',
                'AZURE_OPENAI_ENDPOINT',
                'AZURE_OPENAI_DEPLOYMENT_NAME',
                'PINECONE_API_KEY'
            ]

            for field in expected_missing:
                assert field in missing

    def test_config_with_empty_strings(self):
        """Test configuration with empty string values."""
        test_env = {
            'AZURE_OPENAI_API_KEY': '',
            'AZURE_OPENAI_ENDPOINT': '',
            'AZURE_OPENAI_DEPLOYMENT_NAME': '',
            'PINECONE_API_KEY': ''
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is False

            # Empty strings should be treated as None
            assert config.azure_openai_api_key is None or config.azure_openai_api_key == ''
            assert config.azure_openai_endpoint is None or config.azure_openai_endpoint == ''

    def test_config_case_sensitivity(self):
        """Test that environment variables are case sensitive."""
        test_env = {
            'azure_openai_api_key': 'test_key',  # lowercase
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            # Should not pick up lowercase version
            assert config.azure_openai_api_key is None
            assert config.validate() is False

    def test_config_with_extra_whitespace(self):
        """Test configuration handles whitespace in values."""
        test_env = {
            'AZURE_OPENAI_API_KEY': '  test_azure_key  ',
            'AZURE_OPENAI_ENDPOINT': '  https://test.openai.azure.com/  ',
            'AZURE_OPENAI_DEPLOYMENT_NAME': '  test_deployment  ',
            'PINECONE_API_KEY': '  test_pinecone_key  '
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()

            # Values should include whitespace (application should handle trimming if needed)
            assert config.azure_openai_api_key == '  test_azure_key  '
            assert config.azure_openai_endpoint == '  https://test.openai.azure.com/  '

    def test_config_boolean_conversion(self):
        """Test handling of boolean-like environment variables."""
        # Config class doesn't have boolean fields currently, but test for future
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test_azure_key',
            'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment',
            'PINECONE_API_KEY': 'test_pinecone_key'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is True

    def test_config_special_characters(self):
        """Test configuration with special characters in values."""
        test_env = {
            'AZURE_OPENAI_API_KEY': 'test-key_with.special@chars',
            'AZURE_OPENAI_ENDPOINT': 'https://test-resource.openai.azure.com/',
            'AZURE_OPENAI_DEPLOYMENT_NAME': 'test_deployment-v2',
            'PINECONE_API_KEY': 'abcd1234-efgh-5678-ijkl-mnop9012qrst'
        }

        with patch.dict(os.environ, test_env, clear=True):
            config = Config()
            assert config.validate() is True
            assert config.azure_openai_api_key == 'test-key_with.special@chars'
            assert config.pinecone_api_key == 'abcd1234-efgh-5678-ijkl-mnop9012qrst'

if __name__ == "__main__":
    pytest.main([__file__, "-v"])