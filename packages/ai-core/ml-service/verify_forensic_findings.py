#!/usr/bin/env python3
"""
Re-verify forensic findings with detailed evidence
"""
import os
import sys
import io
import json
import torch

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (AI_CORE, os.path.join(AI_CORE, "models")):
    if p not in sys.path:
        sys.path.insert(0, p)

from model_registry import registry

def verify_checkpoint_info(model_id):
    """Verify checkpoint details"""
    m = registry.get(model_id)
    if not m:
        return None
    
    ckpt_path = m["checkpoint"]
    
    # Load checkpoint
    ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=False)
    
    info = {
        "model_id": model_id,
        "checkpoint_path": ckpt_path,
        "file_size_mb": os.path.getsize(ckpt_path) / (1024 * 1024),
        "keys": list(ckpt.keys()) if isinstance(ckpt, dict) else ["<not a dict>"],
    }
    
    if isinstance(ckpt, dict):
        if "model_state_dict" in ckpt:
            # Count parameters
            total_params = 0
            for k, v in ckpt["model_state_dict"].items():
                if hasattr(v, 'shape'):
                    shape = list(v.shape)
                    params = 1
                    for dim in shape:
                        params *= dim
                    total_params += params
            info["actual_params"] = total_params
            info["expected_params"] = m.get("expected_params")
            info["param_match"] = total_params == m.get("expected_params")
        
        if "step" in ckpt:
            info["training_step"] = ckpt["step"]
        if "epoch" in ckpt:
            info["training_epoch"] = ckpt["epoch"]
        if "config" in ckpt:
            info["has_config"] = True
            info["config_preview"] = str(ckpt["config"])[:200]
        else:
            info["has_config"] = False
    
    return info

def test_generation_repeatedly(model_id, prompt, n=5):
    """Test generation multiple times to check for collapse"""
    results = []
    try:
        for i in range(n):
            txt, prov = registry.generate(
                model_id,
                prompt,
                max_new_tokens=64,
                temperature=0.7,
                do_sample=True
            )
            results.append({
                "attempt": i+1,
                "output": txt,
                "length": len(txt),
                "model_used": prov.get("model_id")
            })
    except Exception as e:
        return {"error": str(e)}
    
    # Check for collapse
    unique_outputs = set(r["output"] for r in results)
    is_collapsed = len(unique_outputs) == 1
    
    return {
        "prompt": prompt,
        "results": results,
        "unique_outputs": len(unique_outputs),
        "is_collapsed": is_collapsed,
        "most_common": max(set(r["output"] for r in results), key=lambda x: [r["output"] for r in results].count(x)) if results else ""
    }

def main():
    print("=" * 80)
    print("RE-VERIFY FORENSIC FINDINGS")
    print("=" * 80)
    
    # Test prompts
    prompts = [
        "Hello",
        "What is the capital of Bangladesh?",
        "Explain how a neural network works."
    ]
    
    models = ["nexus-core-01", "nexus-core-02", "nexus-core-03", "nexus-core-04", "nexus-medium"]
    
    for model_id in models:
        print(f"\n{'='*80}")
        print(f"Model: {model_id}")
        print(f"{'='*80}")
        
        # Verify checkpoint
        info = verify_checkpoint_info(model_id)
        if info:
            print(f"File size: {info['file_size_mb']:.2f} MB")
            print(f"Checkpoint keys: {info['keys']}")
            if "actual_params" in info:
                print(f"Actual params: {info['actual_params']:,}")
                print(f"Expected params: {info['expected_params']:,}")
                print(f"Match: {info['param_match']}")
            if "training_step" in info:
                print(f"Training step: {info['training_step']}")
            if "training_epoch" in info:
                print(f"Training epoch: {info['training_epoch']}")
        
        # Test generation with first prompt only (repeated 5 times)
        test_result = test_generation_repeatedly(model_id, prompts[0], n=5)
        if "error" in test_result:
            print(f"Generation error: {test_result['error']}")
        else:
            print(f"\nCollapse test (5 attempts):")
            print(f"Unique outputs: {test_result['unique_outputs']}/5")
            print(f"Is collapsed: {test_result['is_collapsed']}")
            if test_result['is_collapsed']:
                print(f"Collapsed to: '{test_result['most_common']}'")
            else:
                print(f"Sample outputs:")
                for r in test_result['results'][:3]:
                    print(f"  {r['attempt']}: '{r['output']}'")

if __name__ == "__main__":
    main()
