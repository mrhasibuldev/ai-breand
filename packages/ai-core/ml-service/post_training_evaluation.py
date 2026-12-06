#!/usr/bin/env python3
"""
Post-Training Evaluation Script
Evaluate model performance after training
"""
import json
import os
import sys
import io
import re
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def load_jsonl(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def extract_final_answer(text):
    """Extract final answer from GSM8K format (#### number)"""
    match = re.search(r'####\s*([\d.]+)', text)
    if match:
        return float(match.group(1))
    return None

def evaluate_core03_post_training():
    """Evaluate Core-03 after training"""
    print("="*80)
    print("CORE-03 POST-TRAINING EVALUATION")
    print("="*80)
    
    # Load test data - use absolute path from project root
    base_dir = Path(__file__).parent.parent.parent.parent
    test_path = base_dir / "packages/data/normalized/gsm8k_test.jsonl"
    if not test_path.exists():
        test_path = base_dir / "packages/data/prepared/core03_math_test.jsonl"
    
    if test_path.exists():
        test_data = load_jsonl(test_path)
        print(f"Test records: {len(test_data)}")
        
        # Sample evaluation
        correct = 0
        total = 0
        
        for record in test_data[:50]:  # Sample 50
            for m in record['messages']:
                if m['role'] == 'assistant':
                    answer = extract_final_answer(m['content'])
                    if answer is not None:
                        total += 1
                        # In real evaluation, we'd compare to expected answer
                        # For now, just report extraction
                        if answer:
                            pass  # Would verify against expected
        
        print(f"Answer extraction rate: {total}/50")
        print("Full evaluation requires model generation and expected answer comparison")
    else:
        print("Test data not found")
    
    return {"status": "PARTIAL", "metrics": ["math_accuracy", "explanation_completeness"]}

def evaluate_core02_post_training():
    """Evaluate Core-02 after training"""
    print("\n" + "="*80)
    print("CORE-02 POST-TRAINING EVALUATION")
    print("="*80)
    
    print("Post-training evaluation requires model generation.")
    print("Metrics to evaluate:")
    print("  - Reasoning accuracy on validation set")
    print("  - Instruction adherence")
    print("  - Response relevance")
    print("  - Bengali language quality")
    print("  - Comparison with baseline")
    
    return {"status": "SKIPPED_AWAITING_MODEL_GENERATION", "metrics": ["reasoning_accuracy", "instruction_adherence", "relevance", "bengali_quality"]}

def evaluate_core04_post_training():
    """Evaluate Core-04 after training"""
    print("\n" + "="*80)
    print("CORE-04 POST-TRAINING EVALUATION")
    print("="*80)
    
    print("Post-training evaluation requires model generation.")
    print("Metrics to evaluate:")
    print("  - Bengali QA accuracy on validation set")
    print("  - Response relevance")
    print("  - Instruction adherence")
    print("  - Bengali language quality")
    print("  - Comparison with baseline")
    
    return {"status": "SKIPPED_AWAITING_MODEL_GENERATION", "metrics": ["qa_accuracy", "relevance", "instruction_adherence", "bengali_quality"]}

def main():
    results = {
        "core03": evaluate_core03_post_training(),
        "core02": evaluate_core02_post_training(),
        "core04": evaluate_core04_post_training()
    }
    
    print("\n" + "="*80)
    print("POST-TRAINING EVALUATION SUMMARY")
    print("="*80)
    for model, result in results.items():
        print(f"{model}: {result['status']}")
    
    return results

if __name__ == "__main__":
    main()
