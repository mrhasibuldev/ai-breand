"""
NexusAI Tool Permission Registry
Manage tool permissions and approvals

Creator: Hasibul Only
"""
import os
import sys
import json
import uuid
import psycopg2
from datetime import datetime, timezone
from typing import Dict, List, Optional
from enum import Enum

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

class PermissionLevel(str, Enum):
    LEVEL_0 = "read_only"  # Inspect, search, retrieve
    LEVEL_1 = "reversible"  # Create temp files, generate reports
    LEVEL_2 = "sensitive"  # Modify files, update config
    LEVEL_3 = "high_impact"  # Delete files, production changes, GitHub push

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class ToolPermissionRegistry:
    """Manage tool permissions and approvals"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()

    def _get_db_connection(self):
        env_path = os.path.join(REPO_ROOT, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('DATABASE_URL='):
                        db_url = line.strip().split('=', 1)[1]
                        return psycopg2.connect(db_url)
        raise Exception("DATABASE_URL not found in .env")

    def _ensure_connection(self):
        if self.db_connection and self.db_connection.closed:
            self.db_connection = self._get_db_connection()

    def register_tool(self, tool_id: str, name: str, description: str, permission_level: PermissionLevel, allowed_agents: List[str]) -> str:
        """Register a tool with permission requirements"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                # Map permission levels to risk levels
                risk_mapping = {
                    PermissionLevel.LEVEL_0: "low",
                    PermissionLevel.LEVEL_1: "medium",
                    PermissionLevel.LEVEL_2: "high",
                    PermissionLevel.LEVEL_3: "critical"
                }
                risk_level = risk_mapping.get(permission_level, "medium")

                cur.execute("""
                    INSERT INTO nexus.tool_permissions
                    (id, tool_id, tool_name, tool_category, description, risk_level, allowed_agents, status, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', clock_timestamp(), clock_timestamp())
                """, (str(uuid.uuid4()), tool_id, name, "system", description, risk_level, json.dumps(allowed_agents)))
                self.db_connection.commit()
            print(f"[ToolRegistry] Registered tool: {tool_id}")
            return tool_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[ToolRegistry] Error registering tool: {e}")
            raise

    def check_permission(self, account_id: str, tool_id: str, agent_id: str) -> bool:
        """Check if agent has permission to use tool"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("SELECT risk_level, allowed_agents FROM nexus.tool_permissions WHERE tool_id = %s", (tool_id,))
                row = cur.fetchone()
                if not row:
                    return False  # Tool not registered, deny by default

                risk_level, allowed_agents = row
                # Handle JSONB decoding
                if isinstance(allowed_agents, str):
                    allowed = json.loads(allowed_agents)
                else:
                    allowed = allowed_agents if allowed_agents else []

                # Check if agent is allowed
                if agent_id not in allowed:
                    return False

                return True
        except Exception as e:
            print(f"[ToolRegistry] Error checking permission: {e}")
            return False

    def create_approval_request(self, account_id: str, tool_id: str, operation: str, details: Dict) -> str:
        """Create an approval request for sensitive operation"""
        self._ensure_connection()
        approval_id = str(uuid.uuid4())
        try:
            with self.db_connection.cursor() as cur:
                # Schema uses reason field instead of operation_details
                cur.execute("""
                    INSERT INTO nexus.tool_approvals
                    (id, account_id, tool_id, request_id, reason, approval_status, requested_at)
                    VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp())
                """, (approval_id, account_id, tool_id, approval_id, f"{operation}: {json.dumps(details)}", ApprovalStatus.PENDING.value))
                self.db_connection.commit()
            print(f"[ToolRegistry] Created approval request: {approval_id}")
            return approval_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[ToolRegistry] Error creating approval: {e}")
            raise

    def check_approval(self, approval_id: str) -> bool:
        """Check if approval is valid and not expired"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("SELECT approval_status FROM nexus.tool_approvals WHERE id = %s", (approval_id,))
                row = cur.fetchone()
                if not row:
                    return False

                status = row[0]
                if status != ApprovalStatus.APPROVED.value:
                    return False

                return True
        except Exception as e:
            print(f"[ToolRegistry] Error checking approval: {e}")
            return False

    def approve_request(self, approval_id: str, approved_by: str) -> bool:
        """Approve an approval request"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    UPDATE nexus.tool_approvals
                    SET approval_status = %s, approved_by = %s, approved_at = clock_timestamp()
                    WHERE id = %s AND approval_status = %s
                """, (ApprovalStatus.APPROVED.value, approved_by, approval_id, ApprovalStatus.PENDING.value))
                self.db_connection.commit()
            print(f"[ToolRegistry] Approved request: {approval_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[ToolRegistry] Error approving: {e}")
            return False

    def reject_request(self, approval_id: str, rejected_by: str) -> bool:
        """Reject an approval request"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    UPDATE nexus.tool_approvals
                    SET approval_status = %s, approved_by = %s, approved_at = clock_timestamp()
                    WHERE id = %s AND approval_status = %s
                """, (ApprovalStatus.REJECTED.value, rejected_by, approval_id, ApprovalStatus.PENDING.value))
                self.db_connection.commit()
            print(f"[ToolRegistry] Rejected request: {approval_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[ToolRegistry] Error rejecting: {e}")
            return False
