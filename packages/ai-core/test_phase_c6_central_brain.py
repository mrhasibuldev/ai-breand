"""
Test Phase C6 Central Brain Integration
Test Central Brain with skills and agents

Creator: Hasibul Only
"""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "central_brain"))

from central_brain import CentralBrain, ConversationContext, TaskPlan

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C6 Central Brain Integration Test")
    print("=" * 60)

    try:
        brain = CentralBrain()
        print("Central Brain initialized with Stage C components")

        # Get real account ID
        with brain.memory_manager.conversation.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            account_id = str(row[0])

        print(f"Using account_id: {account_id}")

        # Test skill-based execution
        print("\n--- Testing Skill-Based Execution ---")
        context = ConversationContext(
            conversation_id="test-conv",
            user_id=account_id,
            message_history=[{"role": "user", "content": "Summarize this text: This is a test."}],
            language="english"
        )

        plan = TaskPlan(
            plan_id="test-plan",
            user_message="This is a test.",
            steps=[
                {
                    "step_id": 1,
                    "description": "Summarize",
                    "capability_required": "summarization",
                    "model_id": None
                }
            ],
            execution_strategy="sequential"
        )

        result = brain.execute_plan(plan, context)
        print(f"Execution success: {result.success}")
        print(f"Response: {result.response[:100]}...")

        print("\n" + "=" * 60)
        print("Phase C6 Central Brain Integration Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
