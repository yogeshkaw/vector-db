import json
import ast
from typing import Dict, List, Any, Optional
from datetime import datetime

class ConversationProcessor:
    def __init__(self):
        pass

    def parse_json_or_dict(self, data: str) -> Dict[str, Any]:
        """Parse JSON string or Python dict string format."""
        try:
            # First try standard JSON parsing
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            try:
                # Try parsing as Python dict format (single quotes)
                return ast.literal_eval(data)
            except (ValueError, SyntaxError) as e:
                print(f"Error parsing data: {e}")
                # If both fail, try to convert single quotes to double quotes and parse
                try:
                    # Simple conversion - may not handle all edge cases
                    fixed_data = data.replace("'", '"').replace('True', 'true').replace('False', 'false').replace('None', 'null')
                    return json.loads(fixed_data)
                except json.JSONDecodeError as e:
                    print(f"Final parsing attempt failed: {e}")
                    return {}

    def extract_conversation_text(self, conversation_json: Dict[str, Any]) -> str:
        """Convert JSON conversation to readable text format."""
        try:
            text_parts = []

            # Handle transcript format (the new format from the user)
            if 'transcript' in conversation_json:
                transcript = conversation_json['transcript']
                for entry in transcript:
                    if isinstance(entry, dict):
                        role = entry.get('role', 'Unknown')

                        # Skip if not user or agent
                        if role not in ['user', 'agent']:
                            continue

                        # Extract message and original_message
                        message = entry.get('message', '')
                        original_message = entry.get('original_message', '')

                        # Use original_message if available, otherwise use message
                        content = original_message if original_message else message

                        if content:
                            text_parts.append(f"{role}: {content}")

                return "\n".join(text_parts)

            # Handle other JSON structures (existing formats)
            if 'messages' in conversation_json:
                messages = conversation_json['messages']
            elif 'conversation' in conversation_json:
                messages = conversation_json['conversation']
            elif isinstance(conversation_json, list):
                messages = conversation_json
            else:
                # Assume the entire JSON is the conversation
                messages = [conversation_json]

            for message in messages:
                if isinstance(message, dict):
                    speaker = message.get('speaker', message.get('role', message.get('from', 'Unknown')))
                    content = message.get('content', message.get('message', message.get('text', '')))
                    timestamp = message.get('timestamp', message.get('time', ''))

                    if timestamp:
                        text_parts.append(f"[{timestamp}] {speaker}: {content}")
                    else:
                        text_parts.append(f"{speaker}: {content}")
                elif isinstance(message, str):
                    text_parts.append(message)

            return "\n".join(text_parts)
        except Exception as e:
            print(f"Error extracting conversation text: {e}")
            return str(conversation_json)

    def create_metadata(self, conversation_json: Dict[str, Any], extracted_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create metadata for the conversation."""
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "message_count": 0,
            "has_bot": False,
            "has_human": False
        }

        # Handle transcript format (the new format)
        if 'transcript' in conversation_json:
            transcript = conversation_json['transcript']
            # Count only user and agent messages
            relevant_messages = [entry for entry in transcript
                               if isinstance(entry, dict) and entry.get('role') in ['user', 'agent']]

            metadata["message_count"] = len(relevant_messages)

            # Check for bot and human participants
            speakers = set()
            for entry in relevant_messages:
                role = entry.get('role', '')
                speakers.add(role.lower())

            metadata["has_bot"] = 'agent' in speakers
            metadata["has_human"] = 'user' in speakers

            # Add conversation ID if available
            if 'conversation_id' in conversation_json:
                metadata['conversation_id'] = conversation_json['conversation_id']

        else:
            # Handle other formats (existing logic)
            if 'messages' in conversation_json:
                messages = conversation_json['messages']
            elif 'conversation' in conversation_json:
                messages = conversation_json['conversation']
            elif isinstance(conversation_json, list):
                messages = conversation_json
            else:
                messages = [conversation_json]

            metadata["message_count"] = len(messages)

            # Check for bot and human participants
            speakers = set()
            for message in messages:
                if isinstance(message, dict):
                    speaker = message.get('speaker', message.get('role', message.get('from', '')))
                    speakers.add(speaker.lower())

            metadata["has_bot"] = any('bot' in speaker or 'assistant' in speaker or 'agent' in speaker for speaker in speakers)
            metadata["has_human"] = any('user' in speaker or 'human' in speaker or 'person' in speaker for speaker in speakers)

            # Add conversation ID if available
            if 'id' in conversation_json:
                metadata['conversation_id'] = conversation_json['id']

        # Add extracted information
        if 'topics' in extracted_info:
            metadata['topics'] = extracted_info['topics'][:5]  # Limit to 5 topics

        if 'sentiment' in extracted_info:
            metadata['sentiment'] = extracted_info['sentiment']

        if 'entities' in extracted_info:
            metadata['entity_count'] = sum(len(v) if isinstance(v, list) else 0 for v in extracted_info['entities'].values())

        return metadata

    def prepare_documents_for_indexing(self,
                                     conversation_text: str,
                                     extracted_info: Dict[str, Any],
                                     metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prepare documents for vector indexing."""
        documents = []

        # Main conversation document
        main_doc = {
            "id": f"conv_{hash(conversation_text)}_{int(datetime.now().timestamp())}",
            "text": conversation_text,
            "type": "full_conversation",
            "metadata": metadata
        }
        documents.append(main_doc)

        # Individual topic documents if topics were extracted
        if 'topics' in extracted_info and extracted_info['topics']:
            for i, topic in enumerate(extracted_info['topics'][:3]):  # Limit to 3 topics
                topic_doc = {
                    "id": f"topic_{hash(topic)}_{int(datetime.now().timestamp())}_{i}",
                    "text": f"Topic: {topic}\n\nContext: {extracted_info.get('summary', conversation_text[:500])}",
                    "type": "topic",
                    "metadata": {**metadata, "topic": topic}
                }
                documents.append(topic_doc)

        # Summary document if available
        if 'summary' in extracted_info and extracted_info['summary']:
            summary_doc = {
                "id": f"summary_{hash(extracted_info['summary'])}_{int(datetime.now().timestamp())}",
                "text": extracted_info['summary'],
                "type": "summary",
                "metadata": metadata
            }
            documents.append(summary_doc)

        return documents