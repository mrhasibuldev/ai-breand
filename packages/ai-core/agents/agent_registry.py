"""
NexusAI Agent Registry Service
Dynamic agent discovery, registration, and execution

Creator: Hasibul Only
"""
import os
import sys
import json
import uuid
import importlib
import psycopg2
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

# Import contracts
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
from agent_contracts import AgentDefinition, AgentExecutionResult, AgentStatus, AgentExecutionStatus

class AgentRegistry:
    """Dynamic agent registry with PostgreSQL persistence"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()
        self._agents = {}  # In-memory cache
        self._load_from_database()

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

    def _load_from_database(self):
        """Load agents from database"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT agent_id, agent_name, agent_type, description, capabilities,
                           model_dependencies, tool_dependencies, status, metadata
                    FROM nexus.agent_registry
                    WHERE status = 'active'
                """)
                rows = cur.fetchall()
                for row in rows:
                    # Handle JSONB columns - psycopg2 may already decode them
                    def parse_json(val):
                        if val is None:
                            return {}
                        if isinstance(val, (dict, list)):
                            return val
                        if isinstance(val, str):
                            return json.loads(val)
                        return {}

                    self._agents[row[0]] = {
                        "agent_id": row[0],
                        "name": row[1],
                        "type": row[2],
                        "description": row[3],
                        "capabilities": parse_json(row[4]),
                        "model_dependencies": parse_json(row[5]),
                        "tool_dependencies": parse_json(row[6]),
                        "status": row[7],
                        "metadata": parse_json(row[8])
                    }
            print(f"[AgentRegistry] Loaded {len(self._agents)} agents from database")
        except Exception as e:
            print(f"[AgentRegistry] Error loading agents: {e}")

    def register_agent(self, agent_def: AgentDefinition) -> str:
        """Register a new agent"""
        self._ensure_connection()
        try:
            # Check for duplicate
            if agent_def.agent_id in self._agents:
                raise Exception(f"Agent {agent_def.agent_id} already registered")

            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.agent_registry
                    (agent_id, agent_name, agent_type, description, capabilities,
                     model_dependencies, tool_dependencies, requires_permission, status, created_at, updated_at, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'active', clock_timestamp(), clock_timestamp(), %s)
                """, (agent_def.agent_id, agent_def.name, agent_def.specialization, agent_def.description,
                     json.dumps(agent_def.required_capabilities),
                     json.dumps(agent_def.preferred_models),
                     json.dumps(agent_def.available_skills),
                     "true" if agent_def.permission_profile == "elevated" else "false",
                     json.dumps({"version": agent_def.version})))
                self.db_connection.commit()

            self._agents[agent_def.agent_id] = agent_def.dict()
            print(f"[AgentRegistry] Registered agent: {agent_def.agent_id}")
            return agent_def.agent_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[AgentRegistry] Error registering agent: {e}")
            raise

    def get_agent(self, agent_id: str) -> Optional[Dict]:
        """Get agent by ID"""
        return self._agents.get(agent_id)

    def discover_agents(self, capability: str = None) -> List[Dict]:
        """Discover available agents"""
        results = []
        for agent_id, agent in self._agents.items():
            if capability and capability not in agent.get("capabilities", []):
                continue
            results.append(agent)
        return results

    def execute_agent(self, agent_id: str, account_id: str, task_type: str, input_data: Dict, context: Dict) -> AgentExecutionResult:
        """Execute an agent"""
        agent = self.get_agent(agent_id)
        if not agent:
            return AgentExecutionResult(
                execution_id=str(uuid.uuid4()),
                agent_id=agent_id,
                agent_version="unknown",
                status=AgentExecutionStatus.FAILED,
                error=f"Agent {agent_id} not found"
            )

        execution_id = str(uuid.uuid4())
        start_time = datetime.now(timezone.utc)

        try:
            # Load agent handler
            handler_module = f"{agent_id}_agent"
            module_file = os.path.join(AI_CORE, "agents", f"{handler_module}.py")

            spec = importlib.util.spec_from_file_location(handler_module, module_file)
            if spec is None or spec.loader is None:
                raise Exception(f"Could not load agent module for {agent_id}")

            mod = importlib.util.module_from_spec(spec)
            sys.modules[handler_module] = mod
            spec.loader.exec_module(mod)

            handler = getattr(mod, "execute")
            if not callable(handler):
                raise Exception(f"Agent handler is not callable")

            # Execute
            output = handler(input_data, context)

            duration_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000

            # Record execution
            self._record_execution(execution_id, agent_id, account_id, task_type, input_data, output, "completed", duration_ms)

            return AgentExecutionResult(
                execution_id=execution_id,
                agent_id=agent_id,
                agent_version="1.0",
                status=AgentExecutionStatus.COMPLETED,
                output=output,
                execution_duration_ms=duration_ms,
                provenance={"executed_at": datetime.now(timezone.utc).isoformat()}
            )
        except Exception as e:
            duration_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            self._record_execution(execution_id, agent_id, account_id, task_type, input_data, None, "failed", duration_ms, str(e))
            return AgentExecutionResult(
                execution_id=execution_id,
                agent_id=agent_id,
                agent_version="1.0",
                status=AgentExecutionStatus.FAILED,
                error=str(e),
                execution_duration_ms=duration_ms
            )

    def _record_execution(self, execution_id: str, agent_id: str, account_id: str, task_type: str, input_data: Any, output: Any, status: str, duration_ms: float, error: str = None):
        """Record agent execution in database"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.agent_executions
                    (id, agent_id, account_id, execution_id, task_description, input_data, output_data, status, execution_time_ms, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, clock_timestamp())
                """, (str(uuid.uuid4()), agent_id, account_id, execution_id, task_type, json.dumps(input_data), json.dumps(output) if output else None, status, int(duration_ms)))
                self.db_connection.commit()
        except Exception as e:
            print(f"[AgentRegistry] Error recording execution: {e}")
            self.db_connection.rollback()
