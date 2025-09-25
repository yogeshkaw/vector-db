from openai import OpenAI
from typing import List, Dict, Any
import json
from .config import Config
from .ai_client_interface import AIClientInterface

class OpenAIClient(AIClientInterface):
    def __init__(self, config: Config):
        self.config = config
        self.client = OpenAI(api_key=config.openai_api_key)
        self.embedding_model = config.openai_model
        self.chat_model = config.openai_chat_model

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts."""
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=texts
            )

            embeddings = [embedding.embedding for embedding in response.data]
            return embeddings

        except Exception as e:
            print(f"Error generating embeddings: {e}")
            raise

    def extract_conversation_info(self, conversation_text: str) -> Dict[str, Any]:
        """Extract structured information from conversation using OpenAI."""
        try:
            prompt = f"""
            Analyze this conversation and extract structured information in JSON format:

            Conversation:
            {conversation_text}

            Please extract:
            1. "topics": Main topics discussed (array of up to 5 strings)
            2. "questions": Key questions asked (array of strings)
            3. "solutions": Solutions or answers provided (array of strings)
            4. "sentiment": Overall sentiment ("positive", "negative", or "neutral")
            5. "entities": Named entities found (object with arrays for people, organizations, products, etc.)
            6. "summary": Brief conversation summary (string, 1-2 sentences)

            Return only valid JSON format.
            """

            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            content = response.choices[0].message.content

            # Try to parse the JSON response
            try:
                extracted_info = json.loads(content)
                return extracted_info
            except json.JSONDecodeError:
                print("Error parsing JSON response from OpenAI")
                # Fallback response
                return {
                    "topics": ["conversation"],
                    "questions": [],
                    "solutions": [],
                    "sentiment": "neutral",
                    "entities": {},
                    "summary": conversation_text[:200] + "..." if len(conversation_text) > 200 else conversation_text,
                    "error": "Failed to parse LLM response"
                }

        except Exception as e:
            print(f"Error extracting conversation info: {e}")
            return {
                "topics": ["conversation"],
                "questions": [],
                "solutions": [],
                "sentiment": "neutral",
                "entities": {},
                "summary": conversation_text[:200] + "..." if len(conversation_text) > 200 else conversation_text,
                "error": f"OpenAI API error: {str(e)}"
            }