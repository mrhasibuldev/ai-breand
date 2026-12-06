"""
Verification Tests for Phase 1-11 Implementation

Tests that verify the Python modules created in Phases 1-11 can be imported and have basic functionality.
"""

import sys
import os

# Add ai-core to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_central_brain_import():
    """Test that Central Brain can be imported"""
    try:
        from central_brain.central_brain import CentralBrain, ConversationContext, TaskPlan, ExecutionType
        print("[PASS] Central Brain imports successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Central Brain import failed: {e}")
        return False

def test_execution_tracker_import():
    """Test that Execution Tracker can be imported"""
    try:
        from execution_tracker.execution_tracker import ExecutionTracker, ExecutionTrace, ExecutionStep
        print("[PASS] Execution Tracker imports successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Execution Tracker import failed: {e}")
        return False

def test_context_manager_import():
    """Test that Context Manager can be imported"""
    try:
        from context_manager.context_manager import ContextManager, Conversation, Message, MemoryItem
        print("[PASS] Context Manager imports successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Context Manager import failed: {e}")
        return False

def test_tool_registry_import():
    """Test that Tool Registry can be imported"""
    try:
        from tool_registry.tool_registry import ToolRegistry, Tool, ToolResult, ToolType, initialize_built_in_tools
        print("[PASS] Tool Registry imports successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Tool Registry import failed: {e}")
        return False

def test_agent_registry_import():
    """Test that Agent Registry can be imported"""
    try:
        from agent_registry.agent_registry import AgentRegistry, Agent, AgentTask, AgentStatus
        print("[PASS] Agent Registry imports successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Agent Registry import failed: {e}")
        return False

def test_central_brain_basic_functionality():
    """Test basic Central Brain functionality"""
    try:
        from central_brain.central_brain import CentralBrain, ConversationContext
        
        brain = CentralBrain()
        context = ConversationContext(
            conversation_id="test-conv-1",
            user_id="test-user-1"
        )
        
        # Test message understanding
        understanding = brain.understand_message("Hello, how are you?", context)
        assert understanding is not None
        assert "language" in understanding
        assert "intent" in understanding
        
        print("[PASS] Central Brain basic functionality works")
        return True
    except Exception as e:
        print(f"[FAIL] Central Brain basic functionality failed: {e}")
        return False

def test_execution_tracker_basic_functionality():
    """Test basic Execution Tracker functionality"""
    try:
        from execution_tracker.execution_tracker import ExecutionTracker
        
        tracker = ExecutionTracker()
        trace_id = tracker.start_trace("req-1", "user-1")
        assert trace_id is not None
        
        trace = tracker.end_trace(trace_id, "test response", success=True)
        assert trace is not None
        assert trace.success == True
        
        print("[PASS] Execution Tracker basic functionality works")
        return True
    except Exception as e:
        print(f"[FAIL] Execution Tracker basic functionality failed: {e}")
        return False

def test_context_manager_basic_functionality():
    """Test basic Context Manager functionality"""
    try:
        from context_manager.context_manager import ContextManager
        
        manager = ContextManager()
        conv_id = manager.create_conversation("user-1")
        assert conv_id is not None
        
        success = manager.add_message(conv_id, "user", "Hello")
        assert success == True
        
        messages = manager.get_conversation_history(conv_id)
        assert len(messages) == 1
        
        print("[PASS] Context Manager basic functionality works")
        return True
    except Exception as e:
        print(f"[FAIL] Context Manager basic functionality failed: {e}")
        return False

def test_tool_registry_basic_functionality():
    """Test basic Tool Registry functionality"""
    try:
        from tool_registry.tool_registry import ToolRegistry, Tool, ToolType, initialize_built_in_tools
        
        registry = ToolRegistry()
        initialize_built_in_tools(registry)
        
        tools = registry.list_tools()
        assert len(tools) > 0
        
        calculator = registry.get_tool("calculator")
        assert calculator is not None
        
        result = registry.execute_tool("calculator", {"expression": "2 + 2"})
        assert result.success == True
        assert result.result == 4.0
        
        print("[PASS] Tool Registry basic functionality works")
        return True
    except Exception as e:
        print(f"[FAIL] Tool Registry basic functionality failed: {e}")
        return False

def test_agent_registry_basic_functionality():
    """Test basic Agent Registry functionality"""
    try:
        from agent_registry.agent_registry import AgentRegistry, Agent, AgentStatus
        
        registry = AgentRegistry()
        
        agent = Agent(
            agent_id="test-agent-1",
            name="Test Agent",
            description="A test agent",
            capabilities=["test"]
        )
        
        success = registry.register_agent(agent)
        assert success == True
        
        retrieved = registry.get_agent("test-agent-1")
        assert retrieved is not None
        assert retrieved.name == "Test Agent"
        
        print("[PASS] Agent Registry basic functionality works")
        return True
    except Exception as e:
        print(f"[FAIL] Agent Registry basic functionality failed: {e}")
        return False

def test_model_manifests_exist():
    """Test that all 18 model manifests exist"""
    model_ids = [
        "nexusai_bn", "nexusai_en", "nexusai_reasoning", "nexusai_code",
        "nexusai_math", "nexusai_creative", "nexusai_interaction", "nexusai_decision",
        "nexusai_research", "nexusai_vision", "nexusai_image", "nexusai_video",
        "nexusai_audio", "nexusai_agent", "nexusai_memory", "nexusai_science",
        "nexusai_spatial", "nexusai_robotics"
    ]
    
    base_path = os.path.join(os.path.dirname(__file__), 'models')
    
    all_exist = True
    for model_id in model_ids:
        manifest_path = os.path.join(base_path, model_id, 'model_manifest.json')
        if os.path.exists(manifest_path):
            print(f"[PASS] {model_id} manifest exists")
        else:
            print(f"[FAIL] {model_id} manifest missing")
            all_exist = False
    
    return all_exist

def run_all_tests():
    """Run all verification tests"""
    print("=" * 60)
    print("PHASE 1-11 VERIFICATION TESTS")
    print("=" * 60)
    
    results = []
    
    # Import tests
    results.append(("Central Brain Import", test_central_brain_import()))
    results.append(("Execution Tracker Import", test_execution_tracker_import()))
    results.append(("Context Manager Import", test_context_manager_import()))
    results.append(("Tool Registry Import", test_tool_registry_import()))
    results.append(("Agent Registry Import", test_agent_registry_import()))
    
    # Functionality tests
    results.append(("Central Brain Functionality", test_central_brain_basic_functionality()))
    results.append(("Execution Tracker Functionality", test_execution_tracker_basic_functionality()))
    results.append(("Context Manager Functionality", test_context_manager_basic_functionality()))
    results.append(("Tool Registry Functionality", test_tool_registry_basic_functionality()))
    results.append(("Agent Registry Functionality", test_agent_registry_basic_functionality()))
    
    # Manifest tests
    results.append(("Model Manifests", test_model_manifests_exist()))
    
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {name}")
    
    print("=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
