"""
NexusAI Audit Logger
Structured audit logging for security events

Creator: Hasibul Only
"""
import os
import sys
import uuid
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AI_CORE)

class AuditLogger:
    """Structured audit logging"""

    def __init__(self, db_connection=None):
        from skills.skill_registry import SkillRegistry
        temp_registry = SkillRegistry()
        self.db_connection = db_connection or temp_registry.db_connection

        # Register UUID adapter for psycopg2
        try:
            import psycopg2.extras
            psycopg2.extras.register_uuid()
        except Exception as e:
            print(f"[AuditLogger] Warning: Could not register UUID adapter: {e}")

    def log_event(self, account_id: str, action: str, resource_type: str,
                  resource_id: str, outcome: str, correlation_id: Optional[str] = None,
                  metadata: Optional[Dict[str, Any]] = None):
        """Log an audit event"""
        self._ensure_connection()
        try:
            # Convert account_id to UUID object if it's a string
            if isinstance(account_id, str):
                try:
                    account_id = uuid.UUID(account_id)
                except (ValueError, AttributeError):
                    print(f"[AuditLogger] Invalid account_id format: {account_id}")
                    account_id = None

            # Convert correlation_id to UUID object if it's a string
            corr_uuid = None
            if correlation_id:
                if isinstance(correlation_id, str):
                    try:
                        corr_uuid = uuid.UUID(correlation_id)
                    except (ValueError, AttributeError):
                        corr_uuid = None
                elif isinstance(correlation_id, uuid.UUID):
                    corr_uuid = correlation_id

            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.audit_log
                    (account_id, action, resource_type, resource_id, outcome, correlation_id, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (account_id, action, resource_type, resource_id, outcome, corr_uuid, json.dumps(metadata or {})))
                self.db_connection.commit()
        except Exception as e:
            print(f"[AuditLogger] Error logging event: {e}")
            print(f"[AuditLogger] account_id type: {type(account_id)}, value: {account_id}")
            self.db_connection.rollback()
    
    def log_permission_check(self, account_id: str, tool_id: str, agent_id: str, 
                            allowed: bool, correlation_id: Optional[str] = None):
        """Log permission check"""
        self.log_event(
            account_id=account_id,
            action="permission_check",
            resource_type="tool_permission",
            resource_id=tool_id,
            outcome="allowed" if allowed else "denied",
            correlation_id=correlation_id,
            metadata={"tool_id": tool_id, "agent_id": agent_id}
        )
    
    def log_skill_execution(self, account_id: str, skill_id: str, success: bool,
                          correlation_id: Optional[str] = None):
        """Log skill execution"""
        self.log_event(
            account_id=account_id,
            action="skill_execution",
            resource_type="skill",
            resource_id=skill_id,
            outcome="success" if success else "failure",
            correlation_id=correlation_id,
            metadata={"skill_id": skill_id}
        )
    
    def log_agent_execution(self, account_id: str, agent_id: str, success: bool,
                          correlation_id: Optional[str] = None):
        """Log agent execution"""
        self.log_event(
            account_id=account_id,
            action="agent_execution",
            resource_type="agent",
            resource_id=agent_id,
            outcome="success" if success else "failure",
            correlation_id=correlation_id,
            metadata={"agent_id": agent_id}
        )
    
    def _ensure_connection(self):
        """Ensure database connection"""
        if self.db_connection and not self.db_connection.closed:
            return
        from skills.skill_registry import SkillRegistry
        temp_registry = SkillRegistry()
        self.db_connection = temp_registry.db_connection
