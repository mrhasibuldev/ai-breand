"""
Test all models in the registry to verify they can load and generate.
"""

import os
import sys
import torch
import time

# Fix Windows encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add paths
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ai_core_dir)
sys.path.insert(0, os.path.join(ai_core_dir, "ml-service"))

from model_registry import registry

print("="*70)
print("TESTING ALL MODELS IN REGISTRY")
print("="*70)

model_ids = list(registry._models.keys())
results = {}

for model_id in model_ids:
    print(f"\n--- Testing {model_id} ---")
    model_info = registry._models[model_id]
    
    print(f"Name: {model_info['name']}")
    print(f"Expected params: {model_info['expected_params']:,}")
    print(f"Checkpoint: {model_info['checkpoint']}")
    
    # Check if checkpoint exists
    if not os.path.exists(model_info['checkpoint']):
        print(f"❌ Checkpoint not found")
        results[model_id] = {"status": "CHECKPOINT_MISSING", "error": "File not found"}
        continue
    
    # Try to validate
    try:
        ok, why = registry.validate(model_id)
        if not ok:
            print(f"❌ Validation failed: {why}")
            results[model_id] = {"status": "VALIDATION_FAILED", "error": why}
            continue
        print(f"✓ Validation passed")
    except Exception as e:
        print(f"❌ Validation error: {e}")
        results[model_id] = {"status": "VALIDATION_ERROR", "error": str(e)}
        continue
    
    # Try to load
    try:
        start = time.time()
        engine = registry.load(model_id, device="cpu")
        load_time = time.time() - start
        print(f"✓ Loaded in {load_time:.2f}s")
        
        # Try to generate
        test_prompt = "Hello"
        try:
            gen_start = time.time()
            text, prov = registry.generate(model_id, test_prompt, max_new_tokens=10)
            gen_time = time.time() - gen_start
            print(f"✓ Generated: '{text[:50]}...' in {gen_time:.2f}s")
            results[model_id] = {
                "status": "SUCCESS",
                "load_time": load_time,
                "gen_time": gen_time,
                "output": text[:100]
            }
        except Exception as e:
            print(f"❌ Generation failed: {e}")
            results[model_id] = {"status": "GENERATION_FAILED", "error": str(e)}
            
    except Exception as e:
        print(f"❌ Load failed: {e}")
        results[model_id] = {"status": "LOAD_FAILED", "error": str(e)}

print("\n" + "="*70)
print("SUMMARY")
print("="*70)

for model_id, result in results.items():
    status = result['status']
    print(f"{model_id}: {status}")
    if status == "SUCCESS":
        print(f"  Load: {result['load_time']:.2f}s, Gen: {result['gen_time']:.2f}s")
    else:
        print(f"  Error: {result.get('error', 'Unknown')}")
