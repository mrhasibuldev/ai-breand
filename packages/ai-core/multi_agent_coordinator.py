"""
NexusAI Multi-Agent Coordinator
Basic agent collaboration and result consolidation

Creator: Hasibul Only
"""
import os
import sys
from typing import Dict, List, Any

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

class MultiAgentCoordinator:
    """Coordinate multiple agents for complex tasks"""

    def __init__(self, agent_registry):
        self.agent_registry = agent_registry

    def execute_sequential(self, account_id: str, agent_tasks: List[Dict]) -> List[Dict]:
        """Execute agents sequentially"""
        results = []
        context = {}

        for task in agent_tasks:
            agent_id = task["agent_id"]
            task_type = task["task_type"]
            input_data = task["input_data"]

            # Add previous results to context
            input_data["context"] = context

            result = self.agent_registry.execute_agent(agent_id, account_id, task_type, input_data, {})
            results.append(result.dict())

            # Update context with result
            if result.status.value == "completed":
                context[agent_id] = result.output

        return results

    def execute_parallel(self, account_id: str, agent_tasks: List[Dict]) -> List[Dict]:
        """Execute agents in parallel (simplified - sequential for now)"""
        # For safety, execute sequentially for now
        # Real parallel execution would require thread pool
        return self.execute_sequential(account_id, agent_tasks)

    def consolidate_results(self, results: List[Dict]) -> Dict:
        """Consolidate results from multiple agents"""
        consolidated = {
            "agents_executed": len(results),
            "successful": sum(1 for r in results if r.get("status") == "completed"),
            "failed": sum(1 for r in results if r.get("status") == "failed"),
            "results": {}
        }

        for result in results:
            agent_id = result.get("agent_id", "unknown")
            consolidated["results"][agent_id] = result.get("output")

        return consolidated
