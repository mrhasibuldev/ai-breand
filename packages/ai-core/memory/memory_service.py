"""
NexusAI Memory Service
Provides unified memory operations for all memory types with PostgreSQL persistence

Creator: Hasibul Only
"""
import os
import sys
import json
import uuid
import psycopg2
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

sys.path.insert(0, os.path.join(AI_CORE, "database"))
from database.auth_context import AuthContext

class MemoryType(Enum):
    CONVERSATION = "conversation"
    WORKING = "working"
    USER = "user"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    LONG_TERM_KNOWLEDGE = "long_term_knowledge"
    AGENT_EXECUTION = "agent_execution"

@dataclass
class MemoryRecord:
    id: str
    account_id: str
    memory_type: MemoryType
    key: str
    value: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    expires_at: Optional[str] = None
    source_id: Optional[str] = None
    provenance: Dict[str, Any] = field(default_factory=dict)

class MemoryService:
    """Unified memory service using PostgreSQL backend"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()
        self.auth_context = AuthContext(self.db_connection)

    def _get_db_connection(self):
        """Get database connection from environment"""
        env_path = os.path.join(REPO_ROOT, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('DATABASE_URL='):
                        db_url = line.strip().split('=', 1)[1]
                        return psycopg2.connect(db_url)
        raise Exception("DATABASE_URL not found in .env")

    def _ensure_connection(self):
        """Ensure database connection is alive"""
        if self.db_connection and self.db_connection.closed:
            self.db_connection = self._get_db_connection()

    def check_ownership(self, record_id: str, account_id: str) -> bool:
        """Check if a memory record belongs to the given account"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT account_id FROM nexus.memory_records
                    WHERE id = %s
                """, (record_id,))
                row = cur.fetchone()
                if not row:
                    return False
                return row[0] == account_id
        except Exception as e:
            print(f"[MemoryService] Ownership check error: {e}")
            return False

    def store(self, account_id: str, memory_type: MemoryType, key: str,
              value: Any, metadata: Dict = None, ttl_seconds: int = None,
              source_id: str = None) -> str:
        """Store a memory record into memory_records table
        Note: memory_records has category constraint, using 'custom' category
        and storing memory_type in purpose for flexibility
        """
        self._ensure_connection()
        record_id = str(uuid.uuid4())
        expires_at = None
        if ttl_seconds:
            expires_at = (datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).isoformat()

        record = MemoryRecord(
            id=record_id,
            account_id=account_id,
            memory_type=memory_type,
            key=key,
            value=value,
            metadata=metadata or {},
            expires_at=expires_at,
            source_id=source_id,
            provenance={"stored_at": datetime.now(timezone.utc).isoformat()}
        )

        try:
            # Set auth context for RLS
            self.auth_context.set_authenticated_account(account_id)
            
            with self.db_connection.cursor() as cur:
                # Use 'custom' category (allowed by constraint) and store memory_type + key in purpose
                purpose_value = f"{memory_type.value}:{key}"
                cur.execute("""
                    INSERT INTO nexus.memory_records
                    (id, account_id, category, purpose, value, status, created_at, updated_at)
                    VALUES (%s, %s, 'custom', %s, %s, 'approved', clock_timestamp(), clock_timestamp())
                """, (record_id, account_id, purpose_value, json.dumps(value)))
                self.db_connection.commit()
            
            self.auth_context.clear_authenticated_account()
            print(f"[MemoryService] Stored {memory_type.value} memory: {key} for {account_id}")
            return record_id
        except Exception as e:
            self.db_connection.rollback()
            self.auth_context.clear_authenticated_account()
            print(f"[MemoryService] ERROR storing memory: {e}")
            raise

    def retrieve(self, account_id: str, memory_type: MemoryType, key: str) -> Optional[MemoryRecord]:
        """Retrieve a memory record by key from memory_records table"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                purpose_value = f"{memory_type.value}:{key}"
                cur.execute("""
                    SELECT id, account_id, category, purpose, value, created_at, updated_at
                    FROM nexus.memory_records
                    WHERE account_id = %s AND purpose = %s
                    AND status = 'approved' AND deleted_at IS NULL
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (account_id, purpose_value))
                row = cur.fetchone()
                if row:
                    value = row[4]
                    if isinstance(value, str):
                        value = json.loads(value)
                    return MemoryRecord(
                        id=str(row[0]),
                        account_id=str(row[1]),
                        memory_type=memory_type,
                        key=key,
                        value=value,
                        created_at=row[5].isoformat() if row[5] else None,
                        provenance={"retrieved_at": datetime.now(timezone.utc).isoformat()}
                    )
            print(f"[MemoryService] Retrieved {memory_type.value} memory: {key} for {account_id}")
            return None
        except Exception as e:
            print(f"[MemoryService] ERROR retrieving memory: {e}")
            return None

    def search(self, account_id: str, memory_type: MemoryType, query: str,
              limit: int = 10) -> List[MemoryRecord]:
        """Search memory records by text search"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT id, account_id, category, purpose, value, created_at
                    FROM nexus.memory_records
                    WHERE account_id = %s AND purpose LIKE %s
                    AND status = 'approved' AND deleted_at IS NULL
                    AND (purpose ILIKE %s OR value ILIKE %s)
                    ORDER BY created_at DESC
                    LIMIT %s
                """, (account_id, f"{memory_type.value}:%", f"%{query}%", f"%{query}%", limit))
                rows = cur.fetchall()
                records = []
                for row in rows:
                    # Extract key from purpose format: "memory_type:key"
                    purpose = row[3]
                    if ":" in purpose:
                        key = purpose.split(":", 1)[1]
                    else:
                        key = purpose
                    value = row[4]
                    if isinstance(value, str):
                        value = json.loads(value)
                    records.append(MemoryRecord(
                        id=str(row[0]),
                        account_id=str(row[1]),
                        memory_type=memory_type,
                        key=key,
                        value=value,
                        created_at=row[5].isoformat() if row[5] else None
                    ))
            print(f"[MemoryService] Searched {memory_type.value} memory: {query} for {account_id} - found {len(records)}")
            return records
        except Exception as e:
            print(f"[MemoryService] ERROR searching memory: {e}")
            return []

    def update(self, account_id: str, memory_type: MemoryType, key: str,
              value: Any, metadata: Dict = None) -> bool:
        """Update a memory record"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                purpose_value = f"{memory_type.value}:{key}"
                cur.execute("""
                    UPDATE nexus.memory_records
                    SET value = %s, updated_at = clock_timestamp()
                    WHERE account_id = %s AND purpose = %s
                    AND status = 'approved' AND deleted_at IS NULL
                """, (json.dumps(value), account_id, purpose_value))
                self.db_connection.commit()
            print(f"[MemoryService] Updated {memory_type.value} memory: {key} for {account_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[MemoryService] ERROR updating memory: {e}")
            return False

    def delete(self, account_id: str, memory_type: MemoryType, key: str,
              authorized: bool = False) -> bool:
        """Soft delete a memory record"""
        if not authorized:
            raise PermissionError("Not authorized to delete memory")
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                purpose_value = f"{memory_type.value}:{key}"
                cur.execute("""
                    UPDATE nexus.memory_records
                    SET status = 'deleted', deleted_at = clock_timestamp()
                    WHERE account_id = %s AND purpose = %s
                """, (account_id, purpose_value))
                self.db_connection.commit()
            print(f"[MemoryService] Deleted {memory_type.value} memory: {key} for {account_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[MemoryService] ERROR deleting memory: {e}")
            return False

    def get_recent(self, account_id: str, memory_type: MemoryType,
                   limit: int = 10) -> List[MemoryRecord]:
        """Get recent memory records"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT id, account_id, category, purpose, value, created_at
                    FROM nexus.memory_records
                    WHERE account_id = %s AND purpose LIKE %s
                    AND status = 'approved' AND deleted_at IS NULL
                    ORDER BY created_at DESC
                    LIMIT %s
                """, (account_id, f"{memory_type.value}:%", limit))
                rows = cur.fetchall()
                records = []
                for row in rows:
                    # Extract key from purpose format: "memory_type:key"
                    purpose = row[3]
                    if ":" in purpose:
                        key = purpose.split(":", 1)[1]
                    else:
                        key = purpose
                    value = row[4]
                    if isinstance(value, str):
                        value = json.loads(value)
                    records.append(MemoryRecord(
                        id=str(row[0]),
                        account_id=str(row[1]),
                        memory_type=memory_type,
                        key=key,
                        value=value,
                        created_at=row[5].isoformat() if row[5] else None
                    ))
            print(f"[MemoryService] Retrieved recent {memory_type.value} memories for {account_id} - {len(records)} records")
            return records
        except Exception as e:
            print(f"[MemoryService] ERROR getting recent memories: {e}")
            return []

class ConversationMemory(MemoryService):
    """Conversation-specific memory using messages table"""

    def store_conversation_context(self, account_id: str, conversation_id: str,
                                 context: Dict) -> str:
        """Store conversation context in memory_records with 'custom' category"""
        key = f"conversation:{conversation_id}"
        # Use 'custom' category which is allowed by memory_records constraint
        return self.store(account_id, MemoryType.CONVERSATION, key, context)

    def retrieve_conversation_context(self, account_id: str, conversation_id: str) -> Optional[Dict]:
        """Retrieve conversation context"""
        key = f"conversation:{conversation_id}"
        record = self.retrieve(account_id, MemoryType.CONVERSATION, key)
        return record.value if record else None

class WorkingMemory(MemoryService):
    """Short-term working memory with TTL using working_memory table"""

    def store_session_state(self, account_id: str, session_id: str, state: Dict,
                          ttl_seconds: int = 3600) -> str:
        """Store session state with TTL in working_memory table"""
        self._ensure_connection()
        record_id = str(uuid.uuid4())
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)

        try:
            with self.db_connection.cursor() as cur:
                # First try to delete existing record
                cur.execute("""
                    DELETE FROM nexus.working_memory
                    WHERE account_id = %s AND session_id = %s AND memory_key = 'session_state'
                """, (account_id, session_id))

                # Then insert new record - ensure JSON is properly serialized
                state_json = json.dumps(state) if isinstance(state, dict) else state
                cur.execute("""
                    INSERT INTO nexus.working_memory
                    (id, account_id, session_id, memory_key, memory_value, ttl_seconds, created_at, expires_at)
                    VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp(), %s)
                """, (record_id, account_id, session_id, "session_state", state_json,
                     ttl_seconds, expires_at))
                self.db_connection.commit()
            print(f"[WorkingMemory] Stored session state for {account_id}:{session_id}")
            return record_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[WorkingMemory] ERROR storing session state: {e}")
            raise

    def retrieve_session_state(self, account_id: str, session_id: str) -> Optional[Dict]:
        """Retrieve session state from working_memory table"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT memory_value, expires_at
                    FROM nexus.working_memory
                    WHERE account_id = %s AND session_id = %s AND memory_key = 'session_state'
                    AND (expires_at IS NULL OR expires_at > clock_timestamp())
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (account_id, session_id))
                row = cur.fetchone()
                if row:
                    # memory_value is already JSON in the database, but psycopg2 returns it as string
                    value = row[0]
                    if isinstance(value, str):
                        return json.loads(value)
                    elif isinstance(value, dict):
                        return value
            print(f"[WorkingMemory] Retrieved session state for {account_id}:{session_id}")
            return None
        except Exception as e:
            print(f"[WorkingMemory] ERROR retrieving session state: {e}")
            return None

class UserMemory(MemoryService):
    """Long-term user preferences and profile memory using 'preference' category"""

    def store_user_preference(self, account_id: str, preference_key: str,
                             preference_value: Any) -> str:
        """Store user preference with 'preference' category"""
        # Use preference category directly in purpose
        return self.store(account_id, MemoryType.USER, preference_key, preference_value)

    def retrieve_user_preference(self, account_id: str, preference_key: str) -> Optional[Any]:
        """Retrieve user preference"""
        record = self.retrieve(account_id, MemoryType.USER, preference_key)
        return record.value if record else None

class EpisodicMemory(MemoryService):
    """Event-based episodic memory using episodic_memory table"""

    def store_event(self, account_id: str, event_type: str, event_data: Dict,
                   conversation_id: str = None, importance: float = 0.5) -> str:
        """Store an event in episodic_memory table"""
        self._ensure_connection()
        episode_id = str(uuid.uuid4())

        # Convert conversation_id to UUID if it looks like one, otherwise None
        conv_uuid = None
        if conversation_id:
            try:
                import uuid as uuid_lib
                conv_uuid = uuid_lib.UUID(conversation_id)
            except:
                conv_uuid = None

        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.episodic_memory
                    (id, account_id, episode_id, event_type, event_data, timestamp, importance, associated_conversation_id)
                    VALUES (%s, %s, %s, %s, %s, clock_timestamp(), %s, %s)
                """, (episode_id, account_id, episode_id, event_type, json.dumps(event_data),
                     importance, conv_uuid))
                self.db_connection.commit()
            print(f"[EpisodicMemory] Stored event {event_type} for {account_id}")
            return episode_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[EpisodicMemory] ERROR storing event: {e}")
            raise

    def retrieve_recent_events(self, account_id: str, event_type: str = None,
                             limit: int = 10) -> List[Dict]:
        """Retrieve recent events from episodic_memory table"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                if event_type:
                    cur.execute("""
                        SELECT episode_id, event_type, event_data, timestamp, importance, associated_conversation_id
                        FROM nexus.episodic_memory
                        WHERE account_id = %s AND event_type = %s
                        ORDER BY timestamp DESC
                        LIMIT %s
                    """, (account_id, event_type, limit))
                else:
                    cur.execute("""
                        SELECT episode_id, event_type, event_data, timestamp, importance, associated_conversation_id
                        FROM nexus.episodic_memory
                        WHERE account_id = %s
                        ORDER BY timestamp DESC
                        LIMIT %s
                    """, (account_id, limit))
                rows = cur.fetchall()
                events = []
                for row in rows:
                    event_data = row[2]
                    if isinstance(event_data, str):
                        event_data = json.loads(event_data)
                    events.append({
                        "episode_id": row[0],
                        "event_type": row[1],
                        "event_data": event_data,
                        "timestamp": row[3].isoformat() if row[3] else None,
                        "importance": row[4],
                        "conversation_id": str(row[5]) if row[5] else None
                    })
            print(f"[EpisodicMemory] Retrieved {len(events)} events for {account_id}")
            return events
        except Exception as e:
            print(f"[EpisodicMemory] ERROR retrieving events: {e}")
            return []

class SemanticMemory(MemoryService):
    """Concept-based semantic memory using semantic_memory table"""

    def store_concept(self, account_id: str, concept: str, concept_type: str,
                     attributes: Dict, confidence: float = 0.5) -> str:
        """Store a concept in semantic_memory table"""
        self._ensure_connection()
        concept_id = str(uuid.uuid4())

        try:
            with self.db_connection.cursor() as cur:
                # First try to delete existing concept
                cur.execute("""
                    DELETE FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept = %s
                """, (account_id, concept))

                # Then insert new concept
                cur.execute("""
                    INSERT INTO nexus.semantic_memory
                    (id, account_id, concept, concept_type, attributes, confidence, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp(), clock_timestamp())
                """, (concept_id, account_id, concept, concept_type, json.dumps(attributes), confidence))
                self.db_connection.commit()
            print(f"[SemanticMemory] Stored concept {concept} for {account_id}")
            return concept_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[SemanticMemory] ERROR storing concept: {e}")
            raise

    def retrieve_concept(self, account_id: str, concept: str) -> Optional[Dict]:
        """Retrieve a concept from semantic_memory table"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT concept, concept_type, attributes, confidence, relationships
                    FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept = %s
                    LIMIT 1
                """, (account_id, concept))
                row = cur.fetchone()
                if row:
                    attributes = row[2]
                    if isinstance(attributes, str):
                        attributes = json.loads(attributes)
                    relationships = row[4]
                    if isinstance(relationships, str):
                        relationships = json.loads(relationships)
                    return {
                        "concept": row[0],
                        "concept_type": row[1],
                        "attributes": attributes,
                        "confidence": row[3],
                        "relationships": relationships
                    }
            print(f"[SemanticMemory] Retrieved concept {concept} for {account_id}")
            return None
        except Exception as e:
            print(f"[SemanticMemory] ERROR retrieving concept: {e}")
            return None

class LongTermKnowledge(MemoryService):
    """Long-term knowledge using knowledge tables"""

    def store_knowledge(self, account_id: str, knowledge_type: str,
                        knowledge_data: Dict, source_id: str = None) -> str:
        """Store long-term knowledge"""
        key = f"knowledge:{knowledge_type}:{str(uuid.uuid4())}"
        return self.store(account_id, MemoryType.LONG_TERM_KNOWLEDGE, key,
                       knowledge_data, source_id=source_id)

    def retrieve_knowledge(self, account_id: str, query: str,
                          limit: int = 5) -> List[Dict]:
        """Retrieve knowledge"""
        return self.search(account_id, MemoryType.LONG_TERM_KNOWLEDGE, query, limit)

class AgentExecutionMemory(MemoryService):
    """Agent execution history and state"""

    def store_execution_state(self, account_id: str, agent_id: str, execution_id: str,
                             state: Dict) -> str:
        """Store agent execution state"""
        key = f"agent_execution:{agent_id}:{execution_id}"
        return self.store(account_id, MemoryType.AGENT_EXECUTION, key, state)

    def retrieve_execution_state(self, account_id: str, agent_id: str,
                              execution_id: str) -> Optional[Dict]:
        """Retrieve agent execution state"""
        key = f"agent_execution:{agent_id}:{execution_id}"
        record = self.retrieve(account_id, MemoryType.AGENT_EXECUTION, key)
        return record.value if record else None

# Unified memory manager
class UnifiedMemoryManager:
    """Manages all memory types with shared database connection"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        self.conversation = ConversationMemory(db_connection)
        self.working = WorkingMemory(db_connection)
        self.user = UserMemory(db_connection)
        self.episodic = EpisodicMemory(db_connection)
        self.semantic = SemanticMemory(db_connection)
        self.knowledge = LongTermKnowledge(db_connection)
        self.agent = AgentExecutionMemory(db_connection)

    def get_memory_service(self, memory_type: MemoryType) -> MemoryService:
        """Get the appropriate memory service"""
        services = {
            MemoryType.CONVERSATION: self.conversation,
            MemoryType.WORKING: self.working,
            MemoryType.USER: self.user,
            MemoryType.EPISODIC: self.episodic,
            MemoryType.SEMANTIC: self.semantic,
            MemoryType.LONG_TERM_KNOWLEDGE: self.knowledge,
            MemoryType.AGENT_EXECUTION: self.agent
        }
        return services.get(memory_type)

if __name__ == "__main__":
    print("=" * 60)
    print("Memory Service PostgreSQL Integration Test")
    print("=" * 60)

    try:
        manager = UnifiedMemoryManager()

        # Get a real account ID from database for testing
        test_account_id = None
        try:
            with manager.db_connection.cursor() as cur:
                cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
                row = cur.fetchone()
                if row:
                    test_account_id = str(row[0])
        except:
            test_account_id = "00000000-0000-0000-0000-000000000000"

        print(f"Using account_id: {test_account_id}")

        # Test conversation memory
        conversation_id = "test-conversation-" + str(uuid.uuid4())
        context = {"user_preference": "dark_mode", "language": "english"}

        ctx_id = manager.conversation.store_conversation_context(test_account_id, conversation_id, context)
        print(f"Stored conversation context: {ctx_id}")

        retrieved = manager.conversation.retrieve_conversation_context(test_account_id, conversation_id)
        print(f"Retrieved context: {retrieved}")

        # Test working memory
        session_id = "test-session-" + str(uuid.uuid4())
        state = {"current_step": 1, "total_steps": 5}

        sess_id = manager.working.store_session_state(test_account_id, session_id, state, ttl_seconds=300)
        print(f"Stored session state: {sess_id}")

        sess_retrieved = manager.working.retrieve_session_state(test_account_id, session_id)
        print(f"Retrieved session state: {sess_retrieved}")

        # Test user memory
        pref_id = manager.user.store_user_preference(test_account_id, "theme", "dark")
        print(f"Stored user preference: {pref_id}")

        pref_retrieved = manager.user.retrieve_user_preference(test_account_id, "theme")
        print(f"Retrieved user preference: {pref_retrieved}")

        # Test episodic memory
        event_id = manager.episodic.store_event(test_account_id, "message_sent", {"content": "hello"}, conversation_id)
        print(f"Stored event: {event_id}")

        events = manager.episodic.retrieve_recent_events(test_account_id, "message_sent", limit=5)
        print(f"Retrieved events: {len(events)} events")

        # Test semantic memory
        concept_id = manager.semantic.store_concept(test_account_id, "user_likes_dark_mode", "preference", {"value": True})
        print(f"Stored concept: {concept_id}")

        concept = manager.semantic.retrieve_concept(test_account_id, "user_likes_dark_mode")
        print(f"Retrieved concept: {concept}")

        print("\n" + "=" * 60)
        print("Memory Service PostgreSQL Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if manager and manager.db_connection and not manager.db_connection.closed:
            manager.db_connection.close()
            print("Database connection closed")
