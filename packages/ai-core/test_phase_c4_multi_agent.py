"""
Test Phase C4 Multi-Agent Coordination
Test agent collaboration

Creator: Hasibul Only
"""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "agents"))

from agents.agent_registry import AgentRegistry
from multi_agent_coordinator import MultiAgentCoordinator

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C4 Multi-Agent Coordination Test")
    print("=" * 60)

    try:
        agent_registry = AgentRegistry()
        coordinator = MultiAgentCoordinator(agent_registry)

        with agent_registry.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            account_id = str(row[0])

        print(f"Using account_id: {account_id}")

        # Test sequential execution
        print("\n--- Testing Sequential Execution ---")
        agent_tasks = [
            {"agent_id": "planning", "task_type": "planning", "input_data": {"task": "test"}},
            {"agent_id": "research", "task_type": "research", "input_data": {"query": "test"}},
            {"agent_id": "reasoning", "task_type": "reasoning", "input_data": {"question": "test"}}
        ]

        results = coordinator.execute_sequential(account_id, agent_tasks)
        print(f"Executed {len(results)} agents")

        # Test result consolidation
        print("\n--- Testing Result Consolidation ---")
        consolidated = coordinator.consolidate_results(results)
        print(f"Consolidated: {consolidated['successful']} successful, {consolidated['failed']} failed")

        print("\n" + "=" * 60)
        print("Phase C4 Multi-Agent Coordination Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if agent_registry and agent_registry.db_connection and not agent_registry.db_connection.closed:
            agent_registry.db_connection.close()
            print("Database connection closed")
