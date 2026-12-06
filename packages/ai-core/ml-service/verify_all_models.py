"""
All Six Model Verification Script

Tests all six existing model entries independently with detailed reporting.
"""

import os
import sys
import torch
import json
import time

# Add paths
service_dir = os.path.dirname(os.path.abspath(__file__))
ai_core_dir = os.path.dirname(service_dir)
sys.path.insert(0, ai_core_dir)

from model_registry import registry, MODEL_DEFS

def test_all_models():
    """Test all six models independently"""
    
    print("=" * 80)
    print("ALL SIX MODEL VERIFICATION")
    print("=" * 80)
    
    models_to_test = [
        "nexus-core-01-34m",
        "nexus-core-01",
        "nexus-core-02",
        "nexus-core-03",
        "nexus-core-04",
        "nexus-medium"
    ]
    
    results = []
    
    for model_id in models_to_test:
        print(f"\n{'=' * 80}")
        print(f"TESTING: {model_id}")
        print(f"{'=' * 80}")
        
        model_def = MODEL_DEFS.get(model_id)
        if not model_def:
            print(f"[SKIP] Model not in registry")
            continue
        
        print(f"Name: {model_def['name']}")
        print(f"Architecture: {model_def['architecture']}")
        print(f"Status: {model_def['status']}")
        
        # Skip Core-02 (disabled due to template leakage)
        if model_id == "nexus-core-02":
            print("[SKIP] Core-02 DISABLED - template leakage issue")
            results.append({
                "model_id": model_id,
                "status": "DISABLED",
                "reason": "Template leakage (generates '1. Boil water.' for all prompts)"
            })
            continue
        
        # Test load
        print("\n--- Load Test ---")
        load_start = time.time()
        try:
            engine = registry.load(model_id, device="cpu")
            load_time = time.time() - load_start
            print(f"[OK] Load successful in {load_time:.2f}s")
            
            # Get memory estimate
            if torch.cuda.is_available():
                mem_allocated = torch.cuda.memory_allocated() / (1024**2)
                print(f"  GPU memory: {mem_allocated:.2f} MB")
            else:
                print(f"  CPU inference (no GPU available)")
        except Exception as e:
            print(f"[FAIL] Load failed: {e}")
            results.append({
                "model_id": model_id,
                "status": "LOAD_FAILED",
                "error": str(e)
            })
            continue
        
        # Test generation
        print("\n--- Generation Test ---")
        test_prompts = [
            "Hello, how are you?",
            "What is artificial intelligence?",
            "Calculate 2 + 2"
        ]
        
        generation_results = []
        for prompt in test_prompts:
            print(f"\n  Prompt: '{prompt}'")
            gen_start = time.time()
            try:
                result = registry.generate(model_id, prompt, max_new_tokens=30)
                gen_time = time.time() - gen_start
                
                if isinstance(result, tuple):
                    output = result[0]
                    metadata = result[1] if len(result) > 1 else {}
                elif isinstance(result, dict):
                    output = result.get("generated_text", "")
                    metadata = result
                else:
                    output = str(result)
                    metadata = {}
                
                print(f"  Output: '{output[:100]}...'")
                print(f"  Length: {len(output)}")
                print(f"  Latency: {gen_time:.2f}s")
                print(f"  Generation status: {metadata.get('generation_status', 'unknown')}")
                
                generation_results.append({
                    "prompt": prompt,
                    "output": output,
                    "latency_ms": gen_time * 1000,
                    "empty": len(output.strip()) == 0,
                    "language": "unknown"
                })
            except Exception as e:
                print(f"  [FAIL] Generation failed: {e}")
                generation_results.append({
                    "prompt": prompt,
                    "error": str(e)
                })
        
        # Analyze results
        empty_count = sum(1 for r in generation_results if "error" not in r and r.get("empty", False))
        total_count = len(generation_results)
        
        print(f"\n--- Summary ---")
        print(f"  Total tests: {total_count}")
        print(f"  Empty outputs: {empty_count}")
        print(f"  Success rate: {(total_count - empty_count) / total_count * 100:.1f}%")
        
        results.append({
            "model_id": model_id,
            "status": "TESTED",
            "load_time_s": load_time,
            "generation_results": generation_results,
            "empty_rate": empty_count / total_count if total_count > 0 else 0
        })
    
    # Final summary
    print(f"\n{'=' * 80}")
    print("FINAL SUMMARY")
    print(f"{'=' * 80}")
    
    for r in results:
        print(f"\n{r['model_id']}:")
        print(f"  Status: {r['status']}")
        if "load_time_s" in r:
            print(f"  Load time: {r['load_time_s']:.2f}s")
        if "empty_rate" in r:
            print(f"  Empty rate: {r['empty_rate'] * 100:.1f}%")
        if "reason" in r:
            print(f"  Reason: {r['reason']}")
        if "error" in r:
            print(f"  Error: {r['error']}")
    
    return results

if __name__ == "__main__":
    test_all_models()
