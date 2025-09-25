import os
from dotenv import load_dotenv
from typing import Optional
load_dotenv()

class Config:
    def __init__(self):
        self.azure_openai_api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.azure_openai_deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        self.azure_openai_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-01')

        self.pinecone_api_key = os.getenv('PINECONE_API_KEY')
        self.pinecone_environment = os.getenv('PINECONE_ENVIRONMENT')
        self.pinecone_index_name = os.getenv('PINECONE_INDEX_NAME', 'conversation-vectors')

    def validate(self) -> bool:
        required_fields = [
            self.azure_openai_api_key,
            self.azure_openai_endpoint,
            self.azure_openai_deployment,
            self.pinecone_api_key
        ]
        return all(field is not None for field in required_fields)

    def get_missing_fields(self) -> list[str]:
        missing = []
        if not self.azure_openai_api_key:
            missing.append('AZURE_OPENAI_API_KEY')
        if not self.azure_openai_endpoint:
            missing.append('AZURE_OPENAI_ENDPOINT')
        if not self.azure_openai_deployment:
            missing.append('AZURE_OPENAI_DEPLOYMENT_NAME')
        if not self.pinecone_api_key:
            missing.append('PINECONE_API_KEY')
        return missing