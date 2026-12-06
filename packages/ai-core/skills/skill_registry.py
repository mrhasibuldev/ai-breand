"""
NexusAI Skill Registry Service
Dynamic skill discovery, registration, and execution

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
from dataclasses import dataclass

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

# Import contracts
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
from skill_contracts import SkillDefinition, SkillExecutionResult, SkillStatus, SkillHealth

class SkillRegistry:
    """Dynamic skill registry with PostgreSQL persistence"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()
        self._skills = {}  # In-memory cache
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
        """Load skills from database"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT skill_id, skill_name, skill_category, description,
                           input_schema, output_schema, execution_handler, status, version
                    FROM nexus.skill_registry
                    WHERE status = 'active'
                """)
                rows = cur.fetchall()
                for row in rows:
                    self._skills[row[0]] = {
                        "skill_id": row[0],
                        "name": row[1],
                        "category": row[2],
                        "description": row[3],
                        "input_schema": json.loads(row[4]) if row[4] else {},
                        "output_schema": json.loads(row[5]) if row[5] else {},
                        "execution_handler": row[6],
                        "status": row[7],
                        "version": row[8]
                    }
            print(f"[SkillRegistry] Loaded {len(self._skills)} skills from database")
        except Exception as e:
            print(f"[SkillRegistry] Error loading skills: {e}")

    def register_skill(self, skill_def: SkillDefinition) -> str:
        """Register a new skill with dependency validation"""
        self._ensure_connection()
        try:
            # Check for duplicate
            if skill_def.skill_id in self._skills:
                raise Exception(f"Skill {skill_def.skill_id} already registered")

            # Validate dependencies
            for dep in skill_def.dependencies:
                if dep not in self._skills:
                    print(f"[SkillRegistry] Warning: Dependency {dep} not found for skill {skill_def.skill_id}")

            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.skill_registry
                    (skill_id, skill_name, skill_category, description, input_schema, output_schema,
                     execution_handler, status, version, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', %s, clock_timestamp(), clock_timestamp())
                """, (skill_def.skill_id, skill_def.name, skill_def.category, skill_def.description,
                     json.dumps(skill_def.input_schema), json.dumps(skill_def.output_schema),
                     skill_def.execution_handler, skill_def.version))
                self.db_connection.commit()

            self._skills[skill_def.skill_id] = skill_def.dict()
            print(f"[SkillRegistry] Registered skill: {skill_def.skill_id}")
            return skill_def.skill_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[SkillRegistry] Error registering skill: {e}")
            raise

    def discover_skills(self, category: str = None, capability: str = None) -> List[Dict]:
        """Discover available skills"""
        results = []
        for skill_id, skill in self._skills.items():
            if category and skill.get("category") != category:
                continue
            if capability and capability not in skill.get("required_capabilities", []):
                continue
            results.append(skill)
        return results

    def get_skill(self, skill_id: str) -> Optional[Dict]:
        """Get skill by ID"""
        return self._skills.get(skill_id)

    def execute_skill(self, skill_id: str, account_id: str, input_data: Dict, context: Dict) -> SkillExecutionResult:
        """Execute a skill"""
        skill = self.get_skill(skill_id)
        if not skill:
            return SkillExecutionResult(
                execution_id=str(uuid.uuid4()),
                skill_id=skill_id,
                skill_version="unknown",
                status=SkillStatus.FAILED,
                error=f"Skill {skill_id} not found"
            )

        execution_id = str(uuid.uuid4())
        start_time = datetime.now(timezone.utc)

        try:
            # Import and execute handler using importlib for reliable loading
            handler_module = skill["execution_handler"]

            # Parse handler_module to get module name and function name
            if "." in handler_module:
                module_name, func_name = handler_module.rsplit(".", 1)
            else:
                module_name = handler_module
                func_name = "execute"

            # Build file path
            module_file = os.path.join(AI_CORE, "skills", f"{module_name}.py")

            # Load module using importlib
            spec = importlib.util.spec_from_file_location(module_name, module_file)
            if spec is None or spec.loader is None:
                raise Exception(f"Could not load module spec for {module_name} from {module_file}")

            mod = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = mod
            spec.loader.exec_module(mod)

            # Get handler function
            handler = getattr(mod, func_name)
            if not callable(handler):
                raise Exception(f"Handler {func_name} is not callable in module {module_name}")

            # Execute
            output = handler(input_data, context)

            duration_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000

            # Record execution
            self._record_execution(execution_id, skill_id, account_id, input_data, output, "completed", duration_ms)

            return SkillExecutionResult(
                execution_id=execution_id,
                skill_id=skill_id,
                skill_version=skill.get("version", "1.0"),
                status=SkillStatus.COMPLETED,
                output=output,
                execution_duration_ms=duration_ms,
                provenance={"executed_at": datetime.now(timezone.utc).isoformat()}
            )
        except Exception as e:
            duration_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            import traceback
            error_details = f"{str(e)}\n{traceback.format_exc()}"
            self._record_execution(execution_id, skill_id, account_id, input_data, None, "failed", duration_ms, str(e))
            return SkillExecutionResult(
                execution_id=execution_id,
                skill_id=skill_id,
                skill_version=skill.get("version", "1.0"),
                status=SkillStatus.FAILED,
                error=str(e),
                execution_duration_ms=duration_ms
            )

    def _record_execution(self, execution_id: str, skill_id: str, account_id: str, input_data: Any, output: Any, status: str, duration_ms: float, error: str = None):
        """Record skill execution in database"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.skill_executions
                    (id, skill_id, account_id, execution_id, input_data, output_data, status, execution_time_ms, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, clock_timestamp())
                """, (str(uuid.uuid4()), skill_id, account_id, execution_id, json.dumps(input_data), json.dumps(output) if output else None, status, int(duration_ms)))
                self.db_connection.commit()
        except Exception as e:
            print(f"[SkillRegistry] Error recording execution: {e}")

    def get_skill_health(self, skill_id: str) -> SkillHealth:
        """Get skill health metrics"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT status, execution_time_ms, completed_at
                    FROM nexus.skill_executions
                    WHERE skill_id = %s
                    ORDER BY created_at DESC
                    LIMIT 10
                """, (skill_id,))
                rows = cur.fetchall()

                if not rows:
                    return SkillHealth(skill_id=skill_id, status="unknown")

                completed = sum(1 for r in rows if r[0] == "completed")
                success_rate = completed / len(rows)
                avg_duration = sum(r[1] or 0 for r in rows) / len(rows)

                last_status = rows[0][0]
                health_status = "healthy" if success_rate >= 0.8 else "degraded" if success_rate >= 0.5 else "unhealthy"

                return SkillHealth(
                    skill_id=skill_id,
                    status=health_status,
                    last_execution_status=last_status,
                    success_rate=success_rate,
                    average_duration_ms=avg_duration
                )
        except Exception as e:
            print(f"[SkillRegistry] Error getting health: {e}")
            return SkillHealth(skill_id=skill_id, status="unknown")

    def disable_skill(self, skill_id: str):
        """Disable a skill"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("UPDATE nexus.skill_registry SET status = 'disabled' WHERE skill_id = %s", (skill_id,))
                self.db_connection.commit()
            if skill_id in self._skills:
                self._skills[skill_id]["status"] = "disabled"
            print(f"[SkillRegistry] Disabled skill: {skill_id}")
        except Exception as e:
            print(f"[SkillRegistry] Error disabling skill: {e}")
            raise

    def enable_skill(self, skill_id: str):
        """Enable a skill"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("UPDATE nexus.skill_registry SET status = 'active' WHERE skill_id = %s", (skill_id,))
                self.db_connection.commit()
            if skill_id in self._skills:
                self._skills[skill_id]["status"] = "active"
            print(f"[SkillRegistry] Enabled skill: {skill_id}")
        except Exception as e:
            print(f"[SkillRegistry] Error enabling skill: {e}")
            raise

if __name__ == "__main__":
    print("=" * 60)
    print("Skill Registry Test")
    print("=" * 60)

    try:
        registry = SkillRegistry()
        print(f"Skills loaded: {len(registry._skills)}")

        # Test registration
        from skill_contracts import SkillDefinition
        test_skill = SkillDefinition(
            skill_id="test_conversation",
            name="Conversation Skill",
            description="Handle conversations",
            category="conversation",
            execution_handler="conversation_skill.execute"
        )
        registry.register_skill(test_skill)
        print("Test skill registered")

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
