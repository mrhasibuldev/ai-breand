"""
Test Phase C2 Core Agents
Register and test the 3 core agents

Creator: Hasibul Only
"""
import os
import sys

# Set up paths
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "agents"))

from agent_contracts import AgentDefinition
from agents.agent_registry import AgentRegistry

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C2 Core Agents Test")
    print("=" * 60)

    try:
        registry = AgentRegistry()
        print(f"Registry initialized with {len(registry._agents)} existing agents")

        # Register all 8 agents
        agents_to_register = [
            AgentDefinition(
                agent_id="programming",
                name="Programming Agent",
                description="Handle code analysis and programming tasks",
                specialization="programming",
                supported_tasks=["code_analysis", "code_generation", "debugging"],
                required_capabilities=["code_understanding"],
                available_skills=["code_analysis", "code_generation"]
            ),
            AgentDefinition(
                agent_id="research",
                name="Research Agent",
                description="Handle research and knowledge gathering",
                specialization="research",
                supported_tasks=["research", "knowledge_gathering"],
                required_capabilities=["knowledge_retrieval"],
                available_skills=["knowledge_retrieval", "document_analysis"]
            ),
            AgentDefinition(
                agent_id="planning",
                name="Planning Agent",
                description="Handle task planning and decomposition",
                specialization="planning",
                supported_tasks=["planning", "task_decomposition"],
                required_capabilities=["reasoning"],
                available_skills=["reasoning", "task_organization"]
            ),
            AgentDefinition(
                agent_id="reasoning",
                name="Reasoning Agent",
                description="Handle logical reasoning and analysis",
                specialization="reasoning",
                supported_tasks=["reasoning", "analysis"],
                required_capabilities=["logic"],
                available_skills=["reasoning"]
            ),
            AgentDefinition(
                agent_id="mathematics",
                name="Mathematics and Data Agent",
                description="Handle calculations and data analysis",
                specialization="mathematics",
                supported_tasks=["calculation", "data_analysis"],
                required_capabilities=["computation"],
                available_skills=["mathematics", "calculation"]
            ),
            AgentDefinition(
                agent_id="knowledge",
                name="Knowledge Agent",
                description="Handle knowledge retrieval and synthesis",
                specialization="knowledge",
                supported_tasks=["knowledge_retrieval", "knowledge_synthesis"],
                required_capabilities=["knowledge_graph"],
                available_skills=["knowledge_retrieval"]
            ),
            AgentDefinition(
                agent_id="document",
                name="Document Agent",
                description="Handle document processing and analysis",
                specialization="document",
                supported_tasks=["document_analysis", "document_generation"],
                required_capabilities=["text_processing"],
                available_skills=["document_analysis", "summarization"]
            ),
            AgentDefinition(
                agent_id="system_operations",
                name="System Operations Agent",
                description="Handle system monitoring and operations",
                specialization="system",
                supported_tasks=["health_check", "system_monitoring"],
                required_capabilities=["system_access"],
                available_skills=["file_inspection"]
            )
        ]

        # Get a test account ID
        with registry.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            if row:
                account_id = str(row[0])
            else:
                raise Exception("No accounts found")

        print(f"Using account_id: {account_id}")

        # Register agents
        for agent_def in agents_to_register:
            try:
                registry.register_agent(agent_def)
                print(f"Registered: {agent_def.agent_id}")
            except Exception as e:
                print(f"Failed to register {agent_def.agent_id}: {e}")

        # Test agent execution
        print("\n--- Testing All 8 Agents ---")

        # Test programming agent
        result = registry.execute_agent("programming", account_id, "analyze", {"code": "def hello(): return 'world'"}, {})
        print(f"Programming agent: {result.status}")

        # Test research agent
        result = registry.execute_agent("research", account_id, "research", {"query": "test query"}, {})
        print(f"Research agent: {result.status}")

        # Test planning agent
        result = registry.execute_agent("planning", account_id, "planning", {"task": "build application"}, {})
        print(f"Planning agent: {result.status}")

        # Test reasoning agent
        result = registry.execute_agent("reasoning", account_id, "reasoning", {"question": "Why is X?"}, {})
        print(f"Reasoning agent: {result.status}")

        # Test mathematics agent
        result = registry.execute_agent("mathematics", account_id, "calculate", {"expression": "2+2"}, {})
        print(f"Mathematics agent: {result.status}")

        # Test knowledge agent
        result = registry.execute_agent("knowledge", account_id, "knowledge_retrieval", {"query": "test"}, {})
        print(f"Knowledge agent: {result.status}")

        # Test document agent
        result = registry.execute_agent("document", account_id, "document_analysis", {"document": "Test document"}, {})
        print(f"Document agent: {result.status}")

        # Test system operations agent
        result = registry.execute_agent("system_operations", account_id, "health_check", {}, {})
        print(f"System operations agent: {result.status}")

        print("\n" + "=" * 60)
        print("Phase C2 Core Agents Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if registry and registry.db_connection and not registry.db_connection.closed:
            registry.db_connection.close()
            print("Database connection closed")
