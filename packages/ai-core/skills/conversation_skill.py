"""
Conversation Skill Handler
Handles conversation flow and context

Creator: Hasibul Only
"""
from datetime import datetime

def execute(input_data, context):
    """Conversation skill: no canned text.

    Conversational answers must come from a native model. This handler never
    fabricates prose; callers see an explicit failure instead.
    """
    conversation_id = input_data.get("conversation_id", "")
    return {
        "response": "",
        "conversation_id": conversation_id,
        "skill": "conversation",
        "timestamp": datetime.utcnow().isoformat(),
        "status": "failed",
        "error": "conversation_skill has no native model; answer must be model-generated",
    }
