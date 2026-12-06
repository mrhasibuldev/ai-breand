"""
Test Phase C3 Task Execution Engine
Test task lifecycle and execution

Creator: Hasibul Only
"""
import os
import sys

# Set up paths
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "skills"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "agents"))

from task_engine import TaskExecutionEngine
from skills.skill_registry import SkillRegistry
from agents.agent_registry import AgentRegistry

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C3 Task Execution Engine Test")
    print("=" * 60)

    try:
        skill_registry = SkillRegistry()
        agent_registry = AgentRegistry()
        task_engine = TaskExecutionEngine()

        # Get a test account ID
        with task_engine.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            if row:
                account_id = str(row[0])
            else:
                raise Exception("No accounts found")

        print(f"Using account_id: {account_id}")

        # Test task creation
        print("\n--- Testing Task Creation ---")
        task_id = task_engine.create_task(account_id, "code_analysis", {"code": "def test(): pass"})
        print(f"Created task: {task_id}")

        # Test task planning
        print("\n--- Testing Task Planning ---")
        steps = [
            {"step_id": 1, "description": "Analyze code", "agent": "programming"},
            {"step_id": 2, "description": "Verify results", "agent": "reasoning"}
        ]
        task_engine.plan_task(task_id, steps)
        print(f"Planned task with {len(steps)} steps")

        # Test task execution
        print("\n--- Testing Task Execution ---")
        result = task_engine.execute_task(task_id, skill_registry, agent_registry)
        print(f"Task execution: {result['status']}")
        if "error" in result:
            print(f"  Error: {result['error']}")
        if "result" in result:
            print(f"  Output: {result['result']}")

        # Test task status
        print("\n--- Testing Task Status ---")
        status = task_engine.get_task_status(task_id)
        print(f"Task status: {status['status']}")

        # Test task cancellation
        print("\n--- Testing Task Cancellation ---")
        task_id2 = task_engine.create_task(account_id, "research", {"query": "test"})
        cancelled = task_engine.cancel_task(task_id2)
        print(f"Cancelled task: {cancelled}")

        print("\n" + "=" * 60)
        print("Phase C3 Task Execution Engine Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if task_engine and task_engine.db_connection and not task_engine.db_connection.closed:
            task_engine.db_connection.close()
            print("Database connection closed")
