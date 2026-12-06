"""
Test native model integration with Central Brain

Creator: Hasibul Only
"""
import os
import sys
import io

# Set UTF-8 output for Windows console
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AI_CORE)
sys.path.insert(0, os.path.join(AI_CORE, "central_brain"))

from central_brain.central_brain import CentralBrain, ConversationContext, TaskPlan, TaskStep
import uuid

# Valid account ID from database
VALID_ACCOUNT_ID = "eede6ad1-43eb-4d4f-8736-f07629aa29b5"

def test_native_model_integration():
    """Test native model loading and inference"""
    print("=" * 60)
    print("TEST: Native Model Integration")
    print("=" * 60)

    # Initialize Central Brain
    brain = CentralBrain()

    if not brain.native_model_loader:
        print("[TEST FAIL] Native model loader not initialized")
        return False

    print("[TEST PASS] Native model loader initialized")

    # Test direct model loading
    print("\n--- Test 0: Direct Model Loading ---")
    load_result = brain.native_model_loader.load_model("nexus-core-01", device="cpu")
    print(f"Model load result: {load_result}")
    if load_result:
        print(f"Loaded engines: {list(brain.native_model_loader.engines.keys())}")

    # Test Bengali conversation - direct inference
    print("\n--- Test 1: Bengali Conversation (Direct Inference) ---")
    bengali_message = "তুমি কে?"
    inference_result = brain.execute_native_inference("nexus-core-01", bengali_message, max_new_tokens=32)
    print(f"Success: {inference_result.get('status')}")
    print(f"Response: {inference_result.get('output', 'No output')[:100] if inference_result.get('output') else 'No output'}...")
    print(f"Provenance: {inference_result.get('provenance')}")
    print(f"Error: {inference_result.get('error', 'None')}")

    # Test English conversation - direct inference
    print("\n--- Test 2: English Conversation (Direct Inference) ---")
    english_message = "What is your name?"
    inference_result2 = brain.execute_native_inference("nexus-core-01", english_message, max_new_tokens=32)
    print(f"Success: {inference_result2.get('status')}")
    print(f"Response: {inference_result2.get('output', 'No output')[:100] if inference_result2.get('output') else 'No output'}...")
    print(f"Provenance: {inference_result2.get('provenance')}")
    print(f"Error: {inference_result2.get('error', 'None')}")

    # Test Bengali conversation through Central Brain
    print("\n--- Test 3: Bengali Conversation (Central Brain) ---")
    context = ConversationContext(
        conversation_id=uuid.uuid4(),
        user_id=uuid.UUID(VALID_ACCOUNT_ID)  # Use valid account ID as UUID
    )
    from central_brain.central_brain import TaskStep
    plan = TaskPlan(
        plan_id=str(uuid.uuid4()),
        user_message=bengali_message,
        steps=[TaskStep(step_id=1, description="conversation", capability_required="conversation")],
        execution_strategy="sequential"
    )

    result = brain.execute_plan(plan, context)
    print(f"Success: {result.success}")
    print(f"Response: {result.response[:100] if result.response else 'No response'}...")
    print(f"Execution Type: {result.trace.execution_type}")
    print(f"Model ID: {result.trace.model_id}")

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

    return True

if __name__ == "__main__":
    test_native_model_integration()
