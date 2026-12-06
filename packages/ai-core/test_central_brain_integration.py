"""
Test Central Brain Integration with Dynamic Model Discovery
"""
import os
import sys

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)

from central_brain.central_brain import CentralBrain, ConversationContext
from dynamic_model_discovery import DynamicModelDiscovery

def test_integration():
    print("=" * 60)
    print("Central Brain Integration Test")
    print("=" * 60)

    # 1. Test dynamic discovery
    print("\n1. Testing Dynamic Model Discovery...")
    discovery = DynamicModelDiscovery()
    models = discovery.discover_models()
    print(f"   Discovered {len(models)} models")
    for model_id in models.keys():
        print(f"   - {model_id}")

    # 2. Test Central Brain initialization
    print("\n2. Testing Central Brain Initialization...")
    brain = CentralBrain()
    print(f"   Central Brain initialized")
    print(f"   Registry loaded: {brain.model_registry is not None}")
    if brain.model_registry:
        print(f"   Registry has {len(brain.model_registry._models)} models")

    # 3. Test model selection
    print("\n3. Testing Model Selection...")
    test_cases = [
        ("general_purpose", {"language": "en"}),
        ("reasoning", {"language": "en"}),
        ("math", {"language": "en"}),
        ("knowledge", {"language": "en"}),
    ]

    for capability, constraints in test_cases:
        model_id = brain.select_model(capability, constraints)
        print(f"   Capability '{capability}' with constraints {constraints}: {model_id}")

    # 4. Test model loading
    print("\n4. Testing Model Loading...")
    if brain.model_registry:
        # Test loading a primary model
        test_model = "nexus-core-01"  # Smaller model for faster testing
        engine = brain.load_model(test_model)
        print(f"   Loaded {test_model}: {engine is not None}")

    # 5. Test message understanding
    print("\n5. Testing Message Understanding...")
    test_messages = [
        "Hello, how are you?",
        "What is 2 + 2?",
        "Explain why the sky is blue.",
        "tumi kemon acho?",  # Banglish test
    ]

    for message in test_messages:
        context = ConversationContext(
            conversation_id="test",
            user_id="test_user"
        )
        understanding = brain.understand_message(message, context)
        try:
            print(f"   Message: '{message}'")
        except UnicodeEncodeError:
            print(f"   Message: [non-ASCII text]")
        print(f"   Language: {understanding['language']}, Intent: {understanding['intent']}, Complexity: {understanding['complexity']}")

    # 6. Test task planning
    print("\n6. Testing Task Planning...")
    context = ConversationContext(
        conversation_id="test",
        user_id="test_user"
    )
    plan = brain.plan_task("What is 2 + 2?", context)
    print(f"   Plan ID: {plan.plan_id}")
    print(f"   Steps: {len(plan.steps)}")
    for step in plan.steps:
        print(f"   - Step {step.step_id}: {step.description} (capability: {step.capability_required})")

    print("\n" + "=" * 60)
    print("Integration Test Complete")
    print("=" * 60)

if __name__ == "__main__":
    test_integration()
