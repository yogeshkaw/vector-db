from openai import AzureOpenAI
from typing import List, Dict, Any
import json
from .config import Config
from .ai_client_interface import AIClientInterface

class AzureOpenAIClient(AIClientInterface):
    def __init__(self, config: Config):
        self.config = config
        self.client = AzureOpenAI(
            api_key=config.azure_openai_api_key,
            api_version=config.azure_openai_version,
            azure_endpoint=config.azure_openai_endpoint
        )

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts using Azure OpenAI."""
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=texts
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            raise

    def extract_conversation_info(self, conversation_text: str) -> Dict[str, Any]:
        """Extract structured information from conversation using LLM."""
        prompt = f"""
        Analyze the following conversation between a bot and a person. Extract key information and provide a structured summary.

        Extract:
        1. Main topics discussed
        2. Key questions asked by the person
        3. Important information or solutions provided by the bot
        4. Sentiment/tone of the conversation
        5. Any specific entities mentioned (names, dates, products, etc.)
        6. Summary of the conversation

        Conversation:
        {conversation_text}

        Please provide the response as a JSON object with the following structure:
        {{
            "topics": ["topic1", "topic2"],
            "questions": ["question1", "question2"],
            "solutions": ["solution1", "solution2"],
            "sentiment": "positive/negative/neutral",
            "entities": {{"names": [], "dates": [], "products": [], "other": []}},
            "summary": "Brief summary of the conversation"
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are an expert conversation analyzer. Extract information as requested and respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )

            result = response.choices[0].message.content
            return json.loads(result)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            return {"error": "Failed to parse LLM response", "raw_response": result}
        except Exception as e:
            print(f"Error extracting conversation info: {e}")
            raise