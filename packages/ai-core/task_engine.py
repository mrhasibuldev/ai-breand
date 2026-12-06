"""
NexusAI Task Execution Engine
Task lifecycle, planning, and execution coordination

Creator: Hasibul Only
"""
import os
import sys
import json
import uuid
import psycopg2
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from enum import Enum

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

# REPO_ROOT should be three levels up from task_engine.py to get to the repo root
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    # Note: Database only allows: pending, running, completed, failed, skipped

class TaskExecutionEngine:
    """Central task execution engine"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()
        self._tasks = {}  # In-memory cache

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

    def create_task(self, account_id: str, task_type: str, input_data: Dict, priority: int = 5) -> str:
        """Create a new task with agent execution"""
        self._ensure_connection()
        task_id = str(uuid.uuid4())
        execution_id = str(uuid.uuid4())

        try:
            # First create agent execution (required by agent_tasks foreign key)
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.agent_executions
                    (id, agent_id, account_id, execution_id, task_description, input_data, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, clock_timestamp())
                """, (execution_id, "system", account_id, execution_id, task_type, json.dumps(input_data), "pending"))
                self.db_connection.commit()

            # Then create task linked to execution
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.agent_tasks
                    (id, agent_execution_id, step_number, description, input_data, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp())
                """, (task_id, execution_id, 1, task_type, json.dumps(input_data), TaskStatus.PENDING.value))
                self.db_connection.commit()

            self._tasks[task_id] = {
                "task_id": task_id,
                "execution_id": execution_id,
                "account_id": account_id,
                "task_type": task_type,
                "status": TaskStatus.PENDING.value,
                "priority": priority,
                "input_data": input_data,
                "created_at": datetime.now(timezone.utc).isoformat()
            }

            print(f"[TaskEngine] Created task: {task_id} with execution: {execution_id}")
            return task_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[TaskEngine] Error creating task: {e}")
            raise

    def plan_task(self, task_id: str, steps: List[Dict]) -> bool:
        """Plan task with execution steps"""
        self._ensure_connection()
        try:
            if task_id not in self._tasks:
                raise Exception(f"Task {task_id} not found")

            # Store plan in memory (database doesn't support PLANNING/READY status)
            self._tasks[task_id]["plan"] = steps
            self._tasks[task_id]["status"] = TaskStatus.PENDING.value

            print(f"[TaskEngine] Planned task: {task_id} with {len(steps)} steps")
            return True
        except Exception as e:
            print(f"[TaskEngine] Error planning task: {e}")
            return False

    def execute_task(self, task_id: str, skill_registry, agent_registry) -> Dict:
        """Execute a task with skills and agents"""
        self._ensure_connection()
        try:
            if task_id not in self._tasks:
                raise Exception(f"Task {task_id} not found")

            task = self._tasks[task_id]

            # Update to RUNNING
            with self.db_connection.cursor() as cur:
                cur.execute("UPDATE nexus.agent_tasks SET status = %s WHERE id = %s",
                          (TaskStatus.RUNNING.value, task_id))
                self.db_connection.commit()

            # Simple execution - use appropriate agent based on task type
            task_type = task["task_type"]
            account_id = task["account_id"]
            input_data = task["input_data"]

            # Select agent based on task type
            agent_mapping = {
                "code_analysis": "programming",
                "research": "research",
                "planning": "planning",
                "reasoning": "reasoning",
                "calculation": "mathematics",
                "knowledge_retrieval": "knowledge",
                "document_analysis": "document",
                "health_check": "system_operations"
            }

            agent_id = agent_mapping.get(task_type, "planning")  # Default to planning

            # Execute via agent registry
            result = agent_registry.execute_agent(agent_id, account_id, task_type, input_data, {})

            # Update task status
            final_status = TaskStatus.COMPLETED if result.status.value == "completed" else TaskStatus.FAILED

            with self.db_connection.cursor() as cur:
                cur.execute("UPDATE nexus.agent_tasks SET status = %s WHERE id = %s",
                          (final_status.value, task_id))
                self.db_connection.commit()

            self._tasks[task_id]["status"] = final_status.value
            self._tasks[task_id]["result"] = result.dict()

            print(f"[TaskEngine] Executed task: {task_id} -> {final_status.value}")
            return {"task_id": task_id, "status": final_status.value, "result": result.dict()}

        except Exception as e:
            self.db_connection.rollback()
            print(f"[TaskEngine] Error executing task: {e}")
            return {"task_id": task_id, "status": "failed", "error": str(e)}

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get task status"""
        return self._tasks.get(task_id)

    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task (mark as failed in database since cancelled not supported)"""
        self._ensure_connection()
        try:
            if task_id not in self._tasks:
                return False

            # Database doesn't support cancelled status, use failed
            with self.db_connection.cursor() as cur:
                cur.execute("UPDATE nexus.agent_tasks SET status = %s WHERE id = %s",
                          (TaskStatus.FAILED.value, task_id))
                self.db_connection.commit()

            self._tasks[task_id]["status"] = "cancelled"
            print(f"[TaskEngine] Cancelled task: {task_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[TaskEngine] Error cancelling task: {e}")
            return False
