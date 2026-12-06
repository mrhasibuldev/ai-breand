"""
Runtime Verification Test
Tests actual model loading, tokenizer loading, and native inference

Creator: Hasibul Only
"""
import os
import sys
import time
import uuid

AI_CORE = os.path.dirname(os.path.abspath(__file__))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

ML_SERVICE_PATH = os.path.join(AI_CORE, "ml-service")
if ML_SERVICE_PATH not in sys.path:
    sys.path.insert(0, ML_SERVICE_PATH)

CONTRACTS_PATH = os.path.join(os.path.dirname(AI_CORE), "contracts")
if CONTRACTS_PATH not in sys.path:
    sys.path.insert(0, CONTRACTS_PATH)

from model_registry import ModelRegistry
from model_contracts import InferenceRequest, InferenceResponse, validate_inference_request, validate_inference_response


def test_model_validation():
    """Test model validation"""
    print("\n" + "=" * 60)
    print("1. Model Validation Test")
    print("=" * 60)

    registry = ModelRegistry()
    print(f"Registry loaded with {len(registry._models)} models")

    validation_results = {}
    for model_id in registry._models.keys():
        ok, reason = registry.validate(model_id)
        validation_results[model_id] = (ok, reason)
        status = "VALID" if ok else "INVALID"
        print(f"  {model_id}: {status} ({reason})")

    return registry, validation_results


def test_model_loading(registry):
    """Test actual model loading"""
    print("\n" + "=" * 60)
    print("2. Model Loading Test")
    print("=" * 60)

    # Test loading smaller models first for speed
    test_models = ["nexus-medium", "nexus-core-01"]

    loading_results = {}
    for model_id in test_models:
        if model_id not in registry._models:
            print(f"  {model_id}: SKIP (not in registry)")
            continue

        print(f"\n  Loading {model_id}...")
        start_time = time.time()

        try:
            engine = registry.load(model_id, device="cpu")
            load_time = time.time() - start_time

            if engine:
                print(f"  {model_id}: LOADED in {load_time:.2f}s")
                loading_results[model_id] = {"success": True, "time": load_time}
            else:
                print(f"  {model_id}: FAILED (engine is None)")
                loading_results[model_id] = {"success": False, "error": "engine is None"}

        except Exception as e:
            load_time = time.time() - start_time
            print(f"  {model_id}: FAILED ({e})")
            loading_results[model_id] = {"success": False, "error": str(e), "time": load_time}

    return loading_results


def test_inference(registry):
    """Test actual inference"""
    print("\n" + "=" * 60)
    print("3. Inference Test")
    print("=" * 60)

    # Test with nexus-core-01 (smaller model)
    model_id = "nexus-core-01"
    test_prompts = [
        "Hello",
        "What is 2 + 2?",
        "Explain gravity."
    ]

    inference_results = []

    for prompt in test_prompts:
        print(f"\n  Prompt: '{prompt}'")
        request_id = str(uuid.uuid4())

        try:
            start_time = time.time()
            text, provenance = registry.generate(
                model_id,
                prompt,
                max_new_tokens=32,
                temperature=0.7,
                do_sample=True
            )
            gen_time = time.time() - start_time

            if text:
                print(f"  Response: '{text.strip()}'")
                print(f"  Time: {gen_time:.2f}s")
                print(f"  Provenance: {provenance}")

                inference_results.append({
                    "prompt": prompt,
                    "response": text.strip(),
                    "success": True,
                    "time": gen_time,
                    "provenance": provenance
                })
            else:
                print(f"  Response: EMPTY")
                inference_results.append({
                    "prompt": prompt,
                    "response": "",
                    "success": False,
                    "error": "empty response"
                })

        except Exception as e:
            print(f"  FAILED: {e}")
            inference_results.append({
                "prompt": prompt,
                "response": "",
                "success": False,
                "error": str(e)
            })

    return inference_results


def test_contract_validation():
    """Test contract validation"""
    print("\n" + "=" * 60)
    print("4. Contract Validation Test")
    print("=" * 60)

    # Test valid request
    valid_request = InferenceRequest(
        model_id="nexus-core-01",
        prompt="Test prompt",
        max_new_tokens=64,
        temperature=0.7
    )

    is_valid, errors = validate_inference_request(valid_request)
    print(f"  Valid request: {is_valid}")
    if errors:
        print(f"  Errors: {errors}")

    # Test valid response
    valid_response = InferenceResponse(
        success=True,
        model_id="nexus-core-01",
        text="Test response",
        input_tokens=2,
        output_tokens=2,
        latency_ms=100.0
    )

    is_valid, errors = validate_inference_response(valid_response)
    print(f"  Valid response: {is_valid}")
    if errors:
        print(f"  Errors: {errors}")


def main():
    print("=" * 60)
    print("NEXUSAI RUNTIME VERIFICATION")
    print("=" * 60)

    try:
        # 1. Model validation
        registry, validation_results = test_model_validation()

        # 2. Model loading
        loading_results = test_model_loading(registry)

        # 3. Inference
        inference_results = test_inference(registry)

        # 4. Contract validation
        test_contract_validation()

        # Summary
        print("\n" + "=" * 60)
        print("VERIFICATION SUMMARY")
        print("=" * 60)

        print(f"\nModel Validation:")
        valid_count = sum(1 for ok, _ in validation_results.values() if ok)
        print(f"  Valid: {valid_count}/{len(validation_results)}")

        print(f"\nModel Loading:")
        loaded_count = sum(1 for r in loading_results.values() if r.get("success"))
        print(f"  Loaded: {loaded_count}/{len(loading_results)}")

        print(f"\nInference:")
        success_count = sum(1 for r in inference_results if r.get("success"))
        print(f"  Successful: {success_count}/{len(inference_results)}")

        print("\n" + "=" * 60)
        print("RUNTIME VERIFICATION COMPLETE")
        print("=" * 60)

    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
