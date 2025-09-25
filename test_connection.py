#!/usr/bin/env python3
"""
Test script to diagnose Azure OpenAI connection issues
"""

import sys
import os
from src.config import Config
from src.azure_openai_client import AzureOpenAIClient

def test_connection():
    print("🔧 Azure OpenAI Connection Diagnostics")
    print("=" * 50)

    # Test configuration loading
    print("📋 Configuration Check:")
    config = Config()

    print(f"   API Key: {'✅ SET' if config.azure_openai_api_key and not config.azure_openai_api_key.startswith('your_') else '❌ NOT SET OR PLACEHOLDER'}")
    print(f"   Endpoint: {config.azure_openai_endpoint}")
    print(f"   Deployment: {config.azure_openai_deployment}")
    print(f"   API Version: {config.azure_openai_version}")

    missing = config.get_missing_fields()
    if missing:
        print(f"   ❌ Missing fields: {missing}")
        return False

    # Check for placeholder values
    if (config.azure_openai_endpoint and 'your-resource-name' in config.azure_openai_endpoint):
        print("   ❌ Endpoint contains placeholder 'your-resource-name'")
        return False

    if (config.azure_openai_api_key and config.azure_openai_api_key.startswith('your_')):
        print("   ❌ API Key appears to be placeholder")
        return False

    print("   ✅ Configuration appears valid")

    # Test actual connection
    print("\n🔗 Connection Test:")
    try:
        client = AzureOpenAIClient(config)
        print("   📡 Attempting connection...")

        # Test with simple embedding
        test_text = ["Hello, this is a test."]
        embeddings = client.generate_embeddings(test_text)

        if embeddings and len(embeddings) == 1 and len(embeddings[0]) > 0:
            print(f"   ✅ Connection successful!")
            print(f"   📏 Embedding dimension: {len(embeddings[0])}")
            return True
        else:
            print("   ❌ Invalid response from API")
            return False

    except Exception as e:
        print(f"   ❌ Connection failed: {str(e)}")

        # Additional error diagnostics
        error_str = str(e).lower()
        if 'unauthorized' in error_str or '401' in error_str:
            print("   💡 This looks like an authentication issue. Check your API key.")
        elif 'not found' in error_str or '404' in error_str:
            print("   💡 This looks like an endpoint or deployment issue.")
        elif 'connection' in error_str or 'timeout' in error_str:
            print("   💡 This looks like a network connectivity issue.")
        elif 'ssl' in error_str or 'certificate' in error_str:
            print("   💡 This looks like an SSL/certificate issue.")

        return False

def show_env_file_locations():
    print("\n📁 Environment File Locations:")
    env_files = [
        "/Users/yogeshkawadkar/Desktop/vectore_db/.env",
        "/Users/yogeshkawadkar/Desktop/vectore_db/config/.env"
    ]

    for env_file in env_files:
        if os.path.exists(env_file):
            print(f"   ✅ Found: {env_file}")
        else:
            print(f"   ❌ Missing: {env_file}")

if __name__ == "__main__":
    show_env_file_locations()
    success = test_connection()

    if not success:
        print("\n💡 Troubleshooting Steps:")
        print("1. Ensure you have valid Azure OpenAI credentials")
        print("2. Update config/.env with real values (not placeholders)")
        print("3. Check that your Azure OpenAI deployment is active")
        print("4. Verify network connectivity to Azure")

    sys.exit(0 if success else 1)