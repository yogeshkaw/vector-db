#!/usr/bin/env python3
"""
Test script to diagnose AI provider (OpenAI/Azure OpenAI) and Pinecone connection issues
"""

import sys
import os
from src.config import Config
from src.ai_client_factory import AIClientFactory
from src.pinecone_client import PineconeClient

def test_ai_connection():
    config = Config()
    provider_name = "Azure OpenAI" if config.ai_provider == "azure" else "OpenAI"

    print(f"🔧 {provider_name} Connection Diagnostics")
    print("=" * 50)

    # Test configuration loading
    print("📋 Configuration Check:")
    print(f"   AI Provider: {config.ai_provider}")

    if config.ai_provider == 'azure':
        print(f"   API Key: {'✅ SET' if config.azure_openai_api_key and not config.azure_openai_api_key.startswith('your_') else '❌ NOT SET OR PLACEHOLDER'}")
        print(f"   Endpoint: {config.azure_openai_endpoint}")
        print(f"   Deployment: {config.azure_openai_deployment}")
        print(f"   API Version: {config.azure_openai_version}")
    else:  # openai
        print(f"   API Key: {'✅ SET' if config.openai_api_key and not config.openai_api_key.startswith('your_') else '❌ NOT SET OR PLACEHOLDER'}")
        print(f"   Model: {config.openai_model}")
        print(f"   Chat Model: {config.openai_chat_model}")

    missing = config.get_missing_fields()
    if missing:
        print(f"   ❌ Missing fields: {missing}")
        return False

    print("   ✅ Configuration appears valid")

    # Test actual connection
    print(f"\n🔗 {provider_name} Connection Test:")
    try:
        client = AIClientFactory.create_client(config)
        print("   📡 Attempting connection...")

        # Test with simple embedding
        test_text = ["Hello, this is a test."]
        embeddings = client.generate_embeddings(test_text)

        if embeddings and len(embeddings) == 1 and len(embeddings[0]) > 0:
            print(f"   ✅ {provider_name} connection successful!")
            print(f"   📏 Embedding dimension: {len(embeddings[0])}")
            return True
        else:
            print("   ❌ Invalid response from API")
            return False

    except Exception as e:
        print(f"   ❌ {provider_name} connection failed: {str(e)}")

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

def test_pinecone_connection():
    print("\n🔧 Pinecone Connection Diagnostics")
    print("=" * 50)

    config = Config()
    print("📋 Configuration Check:")
    print(f"   API Key: {'✅ SET' if config.pinecone_api_key and not config.pinecone_api_key.startswith('your_') else '❌ NOT SET OR PLACEHOLDER'}")
    print(f"   Index Name: {config.pinecone_index_name}")
    print(f"   Environment: {getattr(config, 'pinecone_environment', 'Auto-detected')}")

    print("\n🔗 Pinecone Connection Test:")
    try:
        pinecone_client = PineconeClient(config)
        print("   📡 Attempting connection...")

        # Test basic connection
        stats = pinecone_client.get_index_stats()
        print(f"   ✅ Pinecone connection successful!")
        print(f"   📊 Index stats: {stats}")
        return True

    except Exception as e:
        print(f"   ❌ Pinecone connection failed: {str(e)}")

        error_str = str(e).lower()
        if 'unauthorized' in error_str or '401' in error_str:
            print("   💡 This looks like an invalid API key. Generate a new one at https://app.pinecone.io/")
        elif 'not found' in error_str or '404' in error_str:
            print("   💡 Index might not exist or wrong index name.")
        elif 'connection' in error_str or 'timeout' in error_str:
            print("   💡 This looks like a network connectivity issue.")

        return False

def test_connection():
    """Main test function that tests both AI provider and Pinecone"""
    ai_success = test_ai_connection()
    pinecone_success = test_pinecone_connection()

    return ai_success and pinecone_success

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
        config = Config()
        if config.ai_provider == 'azure':
            print("1. Ensure you have valid Azure OpenAI credentials")
            print("2. Update config/.env with real values (not placeholders)")
            print("3. Check that your Azure OpenAI deployment is active")
            print("4. Verify network connectivity to Azure")
        else:
            print("1. Ensure you have a valid OpenAI API key")
            print("2. Check that your OpenAI account has sufficient credits")
            print("3. Verify network connectivity")

        print("5. For Pinecone issues:")
        print("   - Get a fresh API key from https://app.pinecone.io/")
        print("   - Update all .env files with the new key")
        print("   - Ensure your Pinecone account is active")

    sys.exit(0 if success else 1)