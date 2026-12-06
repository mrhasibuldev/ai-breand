"""
Test Central Brain Integration with Memory and Knowledge Services

Creator: Hasibul Only
"""
import os
import sys
import uuid

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

from central_brain.central_brain import CentralBrain, ConversationContext, TaskPlan

if __name__ == "__main__":
    print("=" * 60)
    print("Central Brain Integration Test with Memory/Knowledge")
    print("=" * 60)

    try:
        # Initialize Central Brain with memory and knowledge
        brain = CentralBrain()

        # Get a real account ID
        with brain.memory_manager.conversation.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            if row:
                account_id = str(row[0])
            else:
                raise Exception("No accounts found")

        print(f"Using account_id: {account_id}")

        # Create conversation context
        conversation_id = str(uuid.uuid4())
        context = ConversationContext(
            conversation_id=conversation_id,
            user_id=account_id,
            message_history=[{"role": "user", "content": "What is NexusAI?"}],
            language="english"
        )

        # Test message understanding
        understanding = brain.understand_message("What is NexusAI?", context)
        print(f"Understanding: {understanding}")

        # Test task planning
        plan = brain.plan_task("What is NexusAI?", context)
        print(f"Plan: {plan.plan_id} with {len(plan.steps)} steps")

        # Test memory retrieval
        print(f"Memory context before execution: {context.memory}")

        # Test knowledge retrieval
        print(f"Knowledge context will be retrieved during execution")

        # Execute plan
        result = brain.execute_plan(plan, context)
        print(f"Execution success: {result.success}")
        print(f"Memory context after execution: {context.memory}")

        # Store conversation context
        if brain.memory_manager.conversation:
            brain.memory_manager.conversation.store_conversation_context(
                account_id, conversation_id, {"summary": "User asked about NexusAI"}
            )
            print("Conversation context stored")

        print("\n" + "=" * 60)
        print("Central Brain Integration Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if brain and brain.memory_manager and brain.memory_manager.conversation.db_connection:
            brain.memory_manager.conversation.db_connection.close()
            print("Database connection closed")
