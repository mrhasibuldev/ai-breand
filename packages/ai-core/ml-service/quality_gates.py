#!/usr/bin/env python3
"""
NexusAI Training Quality Gates
Automatic detection of model collapse and training failures
"""
import os
import sys
import io
import json
from collections import Counter

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (AI_CORE, os.path.join(AI_CORE, "models")):
    if p not in sys.path:
        sys.path.insert(0, p)

from model_registry import registry

def detect_collapse(outputs, threshold=0.8):
    """Detect if model has collapsed to single response"""
    if not outputs or len(outputs) == 0:
        return True, "no_outputs"
    
    unique_outputs = len(set(outputs))
    collapse_ratio = unique_outputs / len(outputs)
    
    if collapse_ratio < threshold:
        # Find the collapsed response
        most_common = max(set(outputs), key=outputs.count)
        return True, f"collapsed_to: '{most_common}'"
    
    return False, "no_collapse"

def detect_numeric_collapse(outputs, threshold=0.9):
    """Detect if model outputs only numbers"""
    if not outputs or len(outputs) == 0:
        return True, "no_outputs"
    
    numeric_count = 0
    for o in outputs:
        stripped = o.strip().replace('.', '').replace(',', '')
        if stripped.isdigit():
            numeric_count += 1
    
    numeric_ratio = numeric_count / len(outputs)
    
    if numeric_ratio > threshold:
        return True, f"numeric_only: {numeric_ratio:.2f}"
    
    return False, "no_numeric_collapse"

def detect_empty_outputs(outputs, threshold=0.5):
    """Detect if model outputs empty strings"""
    if not outputs or len(outputs) == 0:
        return True, "no_outputs"
    
    empty_count = sum(1 for o in outputs if not o or not o.strip())
    empty_ratio = empty_count / len(outputs)
    
    if empty_ratio > threshold:
        return True, f"empty_rate: {empty_ratio:.2f}"
    
    return False, "no_empty_issue"

def detect_excessive_repetition(outputs, threshold=0.3):
    """Detect excessive repetition within outputs"""
    if not outputs or len(outputs) == 0:
        return True, "no_outputs"
    
    total_unique_ratio = 0
    for o in outputs:
        words = o.split()
        if len(words) >= 4:
            unique_ratio = len(set(words)) / len(words)
            total_unique_ratio += unique_ratio
    
    avg_unique_ratio = total_unique_ratio / len(outputs)
    
    if avg_unique_ratio < threshold:
        return True, f"repetition: {avg_unique_ratio:.2f}"
    
    return False, "no_repetition_issue"

def detect_loss_divergence(train_losses, val_losses, threshold=10):
    """Detect if validation loss diverges from training loss"""
    if not train_losses or not val_losses:
        return True, "no_losses"
    
    recent_train = train_losses[-10:]
    recent_val = val_losses[-10:]
    
    if len(recent_train) == 0 or len(recent_val) == 0:
        return True, "insufficient_history"
    
    avg_train = sum(recent_train) / len(recent_train)
    avg_val = sum(recent_val) / len(recent_val)
    
    if avg_val > avg_train * threshold:
        return True, f"divergence: train={avg_train:.4f}, val={avg_val:.4f}"
    
    return False, "no_divergence"

def run_quality_gates(model_id, test_prompts, n_attempts=5):
    """Run all quality gates on a model"""
    print(f"\n{'='*80}")
    print(f"QUALITY GATES: {model_id}")
    print(f"{'='*80}")
    
    outputs = []
    
    # Generate outputs
    for prompt in test_prompts:
        for _ in range(n_attempts):
            try:
                txt, _ = registry.generate(
                    model_id,
                    prompt,
                    max_new_tokens=64,
                    temperature=0.7,
                    do_sample=True
                )
                outputs.append(txt)
            except Exception as e:
                print(f"Error generating: {e}")
                outputs.append("")
    
    # Run quality gates
    gates = {
        "collapse": detect_collapse(outputs),
        "numeric_collapse": detect_numeric_collapse(outputs),
        "empty_outputs": detect_empty_outputs(outputs),
        "excessive_repetition": detect_excessive_repetition(outputs),
    }
    
    # Report results
    all_passed = True
    for gate_name, (passed, reason) in gates.items():
        status = "PASS" if passed[0] else "FAIL"
        print(f"  {gate_name}: {status} - {reason}")
        if not passed[0]:
            all_passed = False
    
    # Overall status
    if all_passed:
        print(f"\n  Overall: PASS - Model quality acceptable")
    else:
        print(f"\n  Overall: FAIL - Model has quality issues")
    
    return all_passed, gates

def main():
    print("=" * 80)
    print("NEXUSAI TRAINING QUALITY GATES")
    print("=" * 80)
    
    # Test prompts for quality gates
    test_prompts = [
        "Hello",
        "What is the capital of Bangladesh?",
        "Explain how a neural network works.",
        "What is 2+2?",
    ]
    
    models = ["nexus-core-01", "nexus-core-02", "nexus-core-03", "nexus-core-04", "nexus-medium"]
    
    results = {}
    
    for model_id in models:
        try:
            passed, gates = run_quality_gates(model_id, test_prompts, n_attempts=3)
            results[model_id] = {
                "passed": passed,
                "gates": gates,
            }
        except Exception as e:
            print(f"Error testing {model_id}: {e}")
            results[model_id] = {
                "passed": False,
                "error": str(e),
            }
    
    # Summary
    print("\n" + "=" * 80)
    print("QUALITY GATES SUMMARY")
    print("=" * 80)
    
    for model_id, result in results.items():
        if "error" in result:
            print(f"{model_id}: ERROR - {result['error']}")
        elif result["passed"]:
            print(f"{model_id}: PASS - Quality acceptable")
        else:
            print(f"{model_id}: FAIL - Quality issues detected")
    
    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "quality_gates_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_path}")

if __name__ == "__main__":
    main()
