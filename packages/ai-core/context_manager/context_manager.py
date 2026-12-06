"""
NexusAI Context Manager - Memory and Context

Responsibilities:
- Short-term conversation memory
- Long-term user-approved memory
- Context summarization
- Memory retrieval

Creator: Hasibul only
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid


@dataclass
class Message:
    """Single message in conversation"""
    message_id: str
    role: str  # user, assistant, system
    content: str
    timestamp: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Conversation:
    """Conversation history"""
    conversation_id: str
    user_id: str
    messages: List[Message] = field(default_factory=list)
    language: str = "unknown"
    created_at: float = field(default_factory=lambda: datetime.now().timestamp())
    updated_at: float = field(default_factory=lambda: datetime.now().timestamp())
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryItem:
    """Long-term memory item"""
    memory_id: str
    user_id: str
    key: str
    value: Any
    category: str  # preference, fact, context, etc.
    created_at: float = field(default_factory=lambda: datetime.now().timestamp())
    updated_at: float = field(default_factory=lambda: datetime.now().timestamp())
    expires_at: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContextManager:
    """
    NexusAI Context Manager
    
    Manages conversation context and long-term memory.
    """

    def __init__(self):
        self.conversations: Dict[str, Conversation] = {}
        self.memories: Dict[str, List[MemoryItem]] = {}  # user_id -> list of memories

    def create_conversation(self, user_id: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a new conversation.
        
        Returns:
            conversation_id
        """
        conversation_id = str(uuid.uuid4())
        conversation = Conversation(
            conversation_id=conversation_id,
            user_id=user_id,
            metadata=metadata or {}
        )
        self.conversations[conversation_id] = conversation
        return conversation_id

    def add_message(self, conversation_id: str, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Add a message to a conversation.
        
        Returns:
            True if message added, False if conversation not found
        """
        if conversation_id not in self.conversations:
            return False
        
        message = Message(
            message_id=str(uuid.uuid4()),
            role=role,
            content=content,
            timestamp=datetime.now().timestamp(),
            metadata=metadata or {}
        )
        
        self.conversations[conversation_id].messages.append(message)
        self.conversations[conversation_id].updated_at = datetime.now().timestamp()
        
        return True

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Get a conversation by ID.
        
        Returns:
            Conversation or None if not found
        """
        return self.conversations.get(conversation_id)

    def get_conversation_history(self, conversation_id: str, limit: Optional[int] = None) -> List[Message]:
        """
        Get conversation history.
        
        Returns:
            List of messages
        """
        conversation = self.get_conversation(conversation_id)
        if not conversation:
            return []
        
        if limit:
            return conversation.messages[-limit:]
        
        return conversation.messages

    def get_recent_context(self, conversation_id: str, token_limit: int = 2048) -> str:
        """
        Get recent conversation context for model input.
        
        Returns:
            Formatted context string
        """
        messages = self.get_conversation_history(conversation_id, limit=10)
        
        context_parts = []
        total_tokens = 0
        
        for message in reversed(messages):
            # Rough token estimation (4 chars per token)
            estimated_tokens = len(message.content) // 4
            
            if total_tokens + estimated_tokens > token_limit:
                break
            
            context_parts.append(f"{message.role}: {message.content}")
            total_tokens += estimated_tokens
        
        return "\n".join(reversed(context_parts))

    def store_memory(self, user_id: str, key: str, value: Any, category: str = "general", expires_at: Optional[float] = None, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Store a long-term memory item.
        
        Returns:
            memory_id
        """
        memory_id = str(uuid.uuid4())
        memory = MemoryItem(
            memory_id=memory_id,
            user_id=user_id,
            key=key,
            value=value,
            category=category,
            expires_at=expires_at,
            metadata=metadata or {}
        )
        
        if user_id not in self.memories:
            self.memories[user_id] = []
        
        self.memories[user_id].append(memory)
        return memory_id

    def retrieve_memory(self, user_id: str, key: Optional[str] = None, category: Optional[str] = None) -> List[MemoryItem]:
        """
        Retrieve memory items for a user.
        
        Returns:
            List of MemoryItem
        """
        if user_id not in self.memories:
            return []
        
        memories = self.memories[user_id]
        
        # Filter by key
        if key:
            memories = [m for m in memories if m.key == key]
        
        # Filter by category
        if category:
            memories = [m for m in memories if m.category == category]
        
        # Filter expired
        now = datetime.now().timestamp()
        memories = [m for m in memories if m.expires_at is None or m.expires_at > now]
        
        return memories

    def delete_memory(self, user_id: str, memory_id: str) -> bool:
        """
        Delete a memory item.
        
        Returns:
            True if deleted, False if not found
        """
        if user_id not in self.memories:
            return False
        
        memories = self.memories[user_id]
        for i, memory in enumerate(memories):
            if memory.memory_id == memory_id:
                del memories[i]
                return True
        
        return False

    def summarize_conversation(self, conversation_id: str) -> Optional[str]:
        """
        Summarize a conversation.
        
        Returns:
            Summary string or None if conversation not found
        """
        conversation = self.get_conversation(conversation_id)
        if not conversation or not conversation.messages:
            return None
        
        # Simple summary - in production, this would use a summarization model
        message_count = len(conversation.messages)
        user_messages = [m for m in conversation.messages if m.role == "user"]
        assistant_messages = [m for m in conversation.messages if m.role == "assistant"]
        
        return f"Conversation with {message_count} messages ({len(user_messages)} user, {len(assistant_messages)} assistant). Language: {conversation.language}."

    def clear_expired_memories(self) -> int:
        """
        Clear expired memory items.
        
        Returns:
            Number of memories cleared
        """
        now = datetime.now().timestamp()
        cleared = 0
        
        for user_id, memories in self.memories.items():
            original_count = len(memories)
            self.memories[user_id] = [m for m in memories if m.expires_at is None or m.expires_at > now]
            cleared += original_count - len(self.memories[user_id])
        
        return cleared
