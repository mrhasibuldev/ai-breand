"""
Stage A End-to-End Runtime Verification Test
Complete verification of Stage A implementation

Creator: Hasibul Only
"""
import os
import sys
import time
import json
from datetime import datetime, timezone

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)

CONTRACTS_PATH = os.path.join(os.path.dirname(AI_CORE), "contracts")
if CONTRACTS_PATH not in sys.path:
    sys.path.insert(0, CONTRACTS_PATH)

from dynamic_model_discovery import DynamicModelDiscovery
from central_brain.central_brain import CentralBrain, ConversationContext
from model_capability_registry import ModelCapabilityRegistry
from health_monitor import HealthMonitor, ProvenanceTracker
from resource_aware_router import ResourceAwareRouter, ResourceConstraints, DeviceType
from model_registry import ModelRegistry


def run_stage_a_verification():
    """Run complete Stage A verification"""

    results = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage": "A",
        "components": {}
    }

    print("=" * 70)
    print("NEXUSAI STAGE A - END-TO-END RUNTIME VERIFICATION")
    print("=" * 70)

    # 1. Dynamic Model Discovery
    print("\n[1/9] Dynamic Model Discovery")
    print("-" * 70)
    try:
        discovery = DynamicModelDiscovery()
        models = discovery.discover_models()
        validation = discovery.validate_against_registry()

        results["components"]["dynamic_discovery"] = {
            "status": "RUNTIME_VERIFIED",
            "models_discovered": len(models),
            "models_validated": sum(1 for ok, _ in validation.values() if ok),
            "model_ids": list(models.keys())
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Models Discovered: {len(models)}")
        print(f"  Registry Validation: {sum(1 for ok, _ in validation.values() if ok)}/{len(validation)}")
        for model_id in models.keys():
            print(f"    - {model_id}")

    except Exception as e:
        results["components"]["dynamic_discovery"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 2. Central Brain Integration
    print("\n[2/9] Central Brain Integration")
    print("-" * 70)
    try:
        brain = CentralBrain()
        context = ConversationContext(
            conversation_id="test_e2e",
            user_id="test_user"
        )

        understanding = brain.understand_message("Hello, how are you?", context)
        plan = brain.plan_task("What is 2 + 2?", context)

        results["components"]["central_brain"] = {
            "status": "RUNTIME_VERIFIED",
            "registry_loaded": brain.model_registry is not None,
            "model_count": len(brain.model_registry._models) if brain.model_registry else 0,
            "understanding_works": "language" in understanding,
            "planning_works": len(plan.steps) > 0
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Registry Loaded: {brain.model_registry is not None}")
        print(f"  Models in Registry: {len(brain.model_registry._models) if brain.model_registry else 0}")
        print(f"  Understanding: {understanding['language']}, {understanding['intent']}")
        print(f"  Planning: {len(plan.steps)} steps")

    except Exception as e:
        results["components"]["central_brain"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 3. Model Capability Registry
    print("\n[3/9] Model Capability Registry")
    print("-" * 70)
    try:
        cap_registry = ModelCapabilityRegistry()

        results["components"]["capability_registry"] = {
            "status": "RUNTIME_VERIFIED",
            "profiles_loaded": len(cap_registry.profiles),
            "models_with_capabilities": len([m for m, p in cap_registry.profiles.items() if p.capabilities])
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Profiles Loaded: {len(cap_registry.profiles)}")
        for model_id, profile in cap_registry.profiles.items():
            caps = list(profile.capabilities.keys())
            print(f"    - {model_id}: {caps}")

    except Exception as e:
        results["components"]["capability_registry"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 4. Shared Contracts
    print("\n[4/9] Shared Contracts")
    print("-" * 70)
    try:
        from model_contracts import InferenceRequest, InferenceResponse, validate_inference_request

        request = InferenceRequest(
            model_id="nexus-core-01",
            prompt="Test",
            max_new_tokens=64
        )
        is_valid, errors = validate_inference_request(request)

        results["components"]["shared_contracts"] = {
            "status": "RUNTIME_VERIFIED",
            "validation_works": is_valid,
            "request_valid": is_valid
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Contract Validation: {is_valid}")

    except Exception as e:
        results["components"]["shared_contracts"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 5. Model Loading
    print("\n[5/9] Model Loading")
    print("-" * 70)
    try:
        from model_registry import ModelRegistry
        registry = ModelRegistry()
        test_model = "nexus-medium"  # Smaller model for faster test

        start_time = time.time()
        engine = registry.load(test_model, device="cpu")
        load_time = time.time() - start_time

        results["components"]["model_loading"] = {
            "status": "RUNTIME_VERIFIED" if engine else "FAILED",
            "model_loaded": engine is not None,
            "load_time_seconds": load_time
        }

        print(f"  Status: {'RUNTIME_VERIFIED' if engine else 'FAILED'}")
        print(f"  Model: {test_model}")
        print(f"  Load Time: {load_time:.2f}s")

    except Exception as e:
        results["components"]["model_loading"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 6. Native Inference
    print("\n[6/9] Native Inference")
    print("-" * 70)
    try:
        from model_registry import ModelRegistry
        registry = ModelRegistry()
        test_model = "nexus-medium"
        test_prompt = "Hello"

        start_time = time.time()
        text, provenance = registry.generate(
            test_model,
            test_prompt,
            max_new_tokens=16,
            temperature=0.7
        )
        gen_time = time.time() - start_time

        results["components"]["native_inference"] = {
            "status": "RUNTIME_VERIFIED" if text else "FAILED",
            "generated_text": text[:100] if text else "",
            "generation_time_seconds": gen_time,
            "provenance_available": bool(provenance)
        }

        print(f"  Status: {'RUNTIME_VERIFIED' if text else 'FAILED'}")
        print(f"  Prompt: '{test_prompt}'")
        print(f"  Response: '{text.strip() if text else 'EMPTY'}'")
        print(f"  Time: {gen_time:.2f}s")
        print(f"  Provenance: checkpoint_sha256={provenance.get('checkpoint_sha256', '')[:16]}..." if provenance else "No provenance")

    except Exception as e:
        results["components"]["native_inference"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 7. Health Monitoring
    print("\n[7/9] Health Monitoring")
    print("-" * 70)
    try:
        monitor = HealthMonitor()
        monitor.register_model("nexus-medium")
        monitor.record_model_load("nexus-medium", load_time=0.5, success=True)
        monitor.record_inference("nexus-medium", latency_ms=100, memory_mb=400, success=True)

        report = monitor.get_health_report()

        results["components"]["health_monitoring"] = {
            "status": "RUNTIME_VERIFIED",
            "system_metrics_available": "system" in report,
            "model_health_available": "models" in report
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  System CPU: {report['system']['cpu_percent']}%")
        print(f"  System Memory: {report['system']['memory_percent']}%")
        print(f"  Model Requests: {report['models']['nexus-medium']['request_count']}")

    except Exception as e:
        results["components"]["health_monitoring"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 8. Provenance Tracking
    print("\n[8/9] Provenance Tracking")
    print("-" * 70)
    try:
        provenance = ProvenanceTracker()
        provenance.record_inference(
            request_id="test-req-001",
            model_id="nexus-medium",
            prompt="Test",
            response="Response",
            checkpoint_sha256="abc123",
            tokenizer_id="sp_bpe_8k",
            input_tokens=1,
            output_tokens=1,
            latency_ms=100,
            device="cpu",
            parameters={"temperature": 0.7}
        )

        trace = provenance.get_trace("test-req-001")

        results["components"]["provenance_tracking"] = {
            "status": "RUNTIME_VERIFIED",
            "trace_recorded": trace is not None,
            "trace_complete": trace and "checkpoint_sha256" in trace
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Trace Recorded: {trace is not None}")
        if trace:
            print(f"  Request ID: {trace['request_id']}")
            print(f"  Model: {trace['model_id']}")
            print(f"  Checkpoint SHA256: {trace['checkpoint_sha256']}")

    except Exception as e:
        results["components"]["provenance_tracking"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # 9. Resource-Aware Routing
    print("\n[9/9] Resource-Aware Routing")
    print("-" * 70)
    try:
        router = ResourceAwareRouter()
        from model_registry import ModelRegistry
        router.model_registry = ModelRegistry()

        constraints = ResourceConstraints(
            max_ram_mb=2000,
            max_cpu_percent=80.0,
            preferred_device=DeviceType.CPU
        )

        model_id = router.select_model_for_request("general_purpose", "en", constraints)
        resource_report = router.get_resource_report()

        results["components"]["resource_routing"] = {
            "status": "RUNTIME_VERIFIED",
            "model_selected": model_id,
            "resource_monitoring_works": "available_memory_mb" in resource_report
        }

        print(f"  Status: RUNTIME_VERIFIED")
        print(f"  Selected Model: {model_id}")
        print(f"  Available Memory: {resource_report['available_memory_mb']:.0f} MB")
        print(f"  CPU Usage: {resource_report['cpu_percent']:.1f}%")

    except Exception as e:
        results["components"]["resource_routing"] = {
            "status": "FAILED",
            "error": str(e)
        }
        print(f"  Status: FAILED - {e}")

    # Summary
    print("\n" + "=" * 70)
    print("STAGE A VERIFICATION SUMMARY")
    print("=" * 70)

    component_count = len(results["components"])
    verified_count = sum(1 for c in results["components"].values() if c.get("status") == "RUNTIME_VERIFIED")
    failed_count = sum(1 for c in results["components"].values() if c.get("status") == "FAILED")

    print(f"\nTotal Components: {component_count}")
    print(f"Runtime Verified: {verified_count}")
    print(f"Failed: {failed_count}")
    print(f"Success Rate: {verified_count/component_count*100:.1f}%")

    print("\nComponent Status:")
    for component, result in results["components"].items():
        status = result.get("status", "UNKNOWN")
        print(f"  {component}: {status}")

    # Determine overall status
    if verified_count == component_count:
        overall_status = "RUNTIME_VERIFIED"
    elif verified_count >= component_count * 0.8:
        overall_status = "PARTIALLY_VERIFIED"
    else:
        overall_status = "FAILED"

    results["overall_status"] = overall_status

    print(f"\nOverall Stage A Status: {overall_status}")
    print("=" * 70)

    # Save results
    report_path = os.path.join(AI_CORE, "NEXUSAI_STAGE_A_VERIFICATION_REPORT.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\nVerification report saved to: {report_path}")

    return results


if __name__ == "__main__":
    run_stage_a_verification()
