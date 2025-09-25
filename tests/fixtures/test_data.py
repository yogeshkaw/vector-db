#!/usr/bin/env python3
"""
Test fixtures and sample data for testing
"""

import json
from typing import Dict, List, Any

# Sample conversation data in different formats
SAMPLE_CONVERSATIONS = {
    "standard_format": {
        "id": "conv_standard_001",
        "timestamp": "2024-01-15T10:30:00Z",
        "messages": [
            {
                "speaker": "user",
                "content": "Hello, I'm having trouble with my account login. Can you help me?",
                "timestamp": "2024-01-15T10:30:00Z"
            },
            {
                "speaker": "bot",
                "content": "I'd be happy to help you with your login issue. Let me guide you through some troubleshooting steps.",
                "timestamp": "2024-01-15T10:30:15Z"
            },
            {
                "speaker": "user",
                "content": "I keep getting 'invalid password' even though I'm sure it's correct.",
                "timestamp": "2024-01-15T10:30:30Z"
            },
            {
                "speaker": "bot",
                "content": "This often happens when caps lock is on. Please check your caps lock and try typing your password in a text editor first to see it clearly.",
                "timestamp": "2024-01-15T10:30:45Z"
            },
            {
                "speaker": "user",
                "content": "Oh wow, that was it! Caps lock was on. Thank you so much!",
                "timestamp": "2024-01-15T10:31:00Z"
            },
            {
                "speaker": "bot",
                "content": "You're very welcome! Caps lock issues are more common than you'd think. Is there anything else I can help you with?",
                "timestamp": "2024-01-15T10:31:15Z"
            }
        ]
    },

    "role_format": [
        {
            "role": "user",
            "message": "What are your business hours?",
            "time": "2024-01-15T14:20:00Z"
        },
        {
            "role": "assistant",
            "message": "Our business hours are Monday through Friday, 9 AM to 6 PM EST. We also offer limited weekend support on Saturdays from 10 AM to 2 PM EST.",
            "time": "2024-01-15T14:20:15Z"
        },
        {
            "role": "user",
            "message": "Great, and what about holidays?",
            "time": "2024-01-15T14:20:30Z"
        },
        {
            "role": "assistant",
            "message": "We're closed on major holidays like New Year's Day, Independence Day, Thanksgiving, and Christmas. You can always check our website for the most up-to-date holiday schedule.",
            "time": "2024-01-15T14:20:45Z"
        }
    ],

    "conversation_wrapper": {
        "session_id": "session_789",
        "conversation": [
            {
                "from": "human",
                "text": "I'm interested in upgrading my plan. What options do you have?"
            },
            {
                "from": "ai",
                "text": "We have several upgrade options available. Our Premium plan includes advanced features, priority support, and increased storage. The Enterprise plan offers custom solutions and dedicated account management."
            },
            {
                "from": "human",
                "text": "What's the pricing difference?"
            },
            {
                "from": "ai",
                "text": "The Premium plan is $49/month compared to your current Basic plan at $19/month. Enterprise pricing is customized based on your specific needs. Would you like me to schedule a call to discuss the details?"
            }
        ]
    },

    "minimal_format": {
        "messages": [
            {"speaker": "user", "content": "Hello"},
            {"speaker": "bot", "content": "Hi! How can I help you today?"},
            {"speaker": "user", "content": "Just testing"},
            {"speaker": "bot", "content": "Great! Everything seems to be working fine."}
        ]
    },

    "complex_conversation": {
        "id": "conv_complex_001",
        "timestamp": "2024-01-15T16:00:00Z",
        "session_id": "sess_12345",
        "user_id": "user_67890",
        "metadata": {
            "channel": "web_chat",
            "language": "en",
            "region": "US"
        },
        "messages": [
            {
                "speaker": "user",
                "content": "I'm having issues with my recent order #12345. It was supposed to arrive yesterday but I haven't received it yet.",
                "timestamp": "2024-01-15T16:00:00Z",
                "message_id": "msg_001"
            },
            {
                "speaker": "bot",
                "content": "I'm sorry to hear about the delay with your order #12345. Let me look that up for you right away.",
                "timestamp": "2024-01-15T16:00:15Z",
                "message_id": "msg_002"
            },
            {
                "speaker": "bot",
                "content": "I can see that your order was shipped on January 13th via standard shipping. According to our tracking system, there was a weather delay at the distribution center. Your package is now in transit and should arrive by tomorrow evening.",
                "timestamp": "2024-01-15T16:00:30Z",
                "message_id": "msg_003"
            },
            {
                "speaker": "user",
                "content": "That's frustrating. I needed this for an important meeting today. Is there anything you can do to expedite this or provide compensation?",
                "timestamp": "2024-01-15T16:00:45Z",
                "message_id": "msg_004"
            },
            {
                "speaker": "bot",
                "content": "I completely understand your frustration, and I apologize for the inconvenience. While I can't make the package arrive faster, I can offer you a few options: 1) A full refund if you no longer need the item, 2) A 20% discount on your next order, or 3) Free expedited shipping on your next purchase.",
                "timestamp": "2024-01-15T16:01:00Z",
                "message_id": "msg_005"
            },
            {
                "speaker": "user",
                "content": "I'll take the 20% discount for next time. Can you also send me the tracking number so I can monitor it myself?",
                "timestamp": "2024-01-15T16:01:15Z",
                "message_id": "msg_006"
            },
            {
                "speaker": "bot",
                "content": "Perfect! I've applied a 20% discount to your account for your next purchase. Your tracking number is 1Z999AA1234567890. You can track it at ups.com or I can send you a direct link. Is there anything else I can help you with today?",
                "timestamp": "2024-01-15T16:01:30Z",
                "message_id": "msg_007"
            }
        ]
    }
}

# Expected LLM analysis results for test conversations
EXPECTED_ANALYSIS_RESULTS = {
    "conv_standard_001": {
        "topics": ["account_login", "password_issue", "technical_support"],
        "questions": ["Can you help me?", "Why am I getting invalid password?"],
        "solutions": ["Check caps lock", "Type password in text editor"],
        "sentiment": "positive",
        "entities": {
            "names": [],
            "dates": [],
            "products": ["account"],
            "other": ["password", "caps lock"]
        },
        "summary": "User had login issues due to caps lock being enabled. Issue was resolved successfully."
    },

    "business_hours": {
        "topics": ["business_hours", "support_availability", "holiday_schedule"],
        "questions": ["What are your business hours?", "What about holidays?"],
        "solutions": ["Provided business hours", "Explained holiday policy"],
        "sentiment": "neutral",
        "entities": {
            "names": [],
            "dates": ["Monday through Friday", "Saturdays"],
            "products": [],
            "other": ["9 AM", "6 PM", "EST"]
        },
        "summary": "Customer inquiry about business hours and holiday schedules. Information provided."
    },

    "plan_upgrade": {
        "topics": ["plan_upgrade", "pricing", "features"],
        "questions": ["What upgrade options do you have?", "What's the pricing difference?"],
        "solutions": ["Explained Premium and Enterprise plans", "Provided pricing information"],
        "sentiment": "interested",
        "entities": {
            "names": [],
            "dates": [],
            "products": ["Premium plan", "Enterprise plan", "Basic plan"],
            "other": ["$49/month", "$19/month"]
        },
        "summary": "Customer interested in upgrading their plan. Premium and Enterprise options explained."
    }
}

# Mock embedding vectors (1536 dimensions for text-embedding-ada-002)
MOCK_EMBEDDINGS = {
    "login_issue": [0.1] * 1536,
    "business_hours": [0.2] * 1536,
    "plan_upgrade": [0.3] * 1536,
    "generic_response": [0.5] * 1536
}

# Test search queries and expected results
TEST_SEARCH_QUERIES = {
    "login_problems": {
        "query": "I can't log into my account",
        "expected_matches": ["conv_standard_001"],
        "expected_topics": ["account_login", "password_issue"]
    },
    "business_information": {
        "query": "What are your hours of operation?",
        "expected_matches": ["business_hours"],
        "expected_topics": ["business_hours", "support_availability"]
    },
    "pricing_questions": {
        "query": "How much does the premium plan cost?",
        "expected_matches": ["plan_upgrade"],
        "expected_topics": ["pricing", "plan_upgrade"]
    }
}

# Filter test cases
TEST_FILTERS = {
    "positive_sentiment": {
        "filter": {"sentiment": {"$eq": "positive"}},
        "expected_matches": ["conv_standard_001"]
    },
    "technical_support": {
        "filter": {"topics": {"$in": ["technical_support", "account_login"]}},
        "expected_matches": ["conv_standard_001"]
    },
    "recent_conversations": {
        "filter": {"timestamp": {"$gte": "2024-01-01T00:00:00Z"}},
        "expected_matches": ["conv_standard_001", "business_hours", "plan_upgrade"]
    },
    "bot_conversations": {
        "filter": {"has_bot": {"$eq": True}},
        "expected_matches": ["conv_standard_001", "business_hours", "plan_upgrade"]
    }
}

# Error test cases
ERROR_TEST_CASES = {
    "empty_conversation": {
        "data": {"messages": []},
        "expected_error": "No conversation text found"
    },
    "malformed_json": {
        "data": {"invalid": "structure"},
        "expected_error": None  # Should handle gracefully
    },
    "missing_speaker": {
        "data": {
            "messages": [
                {"content": "Message without speaker"}
            ]
        },
        "expected_error": None  # Should use default speaker
    },
    "missing_content": {
        "data": {
            "messages": [
                {"speaker": "user"}  # No content field
            ]
        },
        "expected_error": None  # Should handle missing content
    }
}

def get_sample_conversation(format_type: str) -> Dict[str, Any]:
    """Get a sample conversation by format type."""
    return SAMPLE_CONVERSATIONS.get(format_type)

def get_expected_analysis(conversation_id: str) -> Dict[str, Any]:
    """Get expected analysis result for a conversation."""
    return EXPECTED_ANALYSIS_RESULTS.get(conversation_id)

def get_mock_embedding(embedding_type: str) -> List[float]:
    """Get a mock embedding vector."""
    return MOCK_EMBEDDINGS.get(embedding_type, MOCK_EMBEDDINGS["generic_response"])

def get_test_search_query(query_name: str) -> Dict[str, Any]:
    """Get a test search query configuration."""
    return TEST_SEARCH_QUERIES.get(query_name)

def get_test_filter(filter_name: str) -> Dict[str, Any]:
    """Get a test filter configuration."""
    return TEST_FILTERS.get(filter_name)

def get_error_test_case(case_name: str) -> Dict[str, Any]:
    """Get an error test case."""
    return ERROR_TEST_CASES.get(case_name)

def create_mock_search_results(conversation_ids: List[str], base_score: float = 0.9) -> List[Dict[str, Any]]:
    """Create mock search results for given conversation IDs."""
    results = []
    for i, conv_id in enumerate(conversation_ids):
        result = {
            "id": conv_id,
            "score": base_score - (i * 0.05),  # Decreasing scores
            "text": f"Mock text for {conv_id}",
            "type": "full_conversation",
            "metadata": {
                "conversation_id": conv_id,
                "timestamp": "2024-01-15T10:30:00Z",
                "topics": ["mock_topic"],
                "sentiment": "neutral"
            }
        }
        results.append(result)
    return results

# Configuration for test environment
TEST_CONFIG = {
    "azure_openai_api_key": "test_azure_key",
    "azure_openai_endpoint": "https://test.openai.azure.com/",
    "azure_openai_deployment": "test_deployment",
    "azure_openai_version": "2024-02-01",
    "pinecone_api_key": "test_pinecone_key",
    "pinecone_index_name": "test-index"
}