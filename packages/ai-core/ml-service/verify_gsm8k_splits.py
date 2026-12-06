#!/usr/bin/env python3
"""
GSM8K Split Verification
Verify official GSM8K source and original split integrity
"""
import json
import os
import sys
import io
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
NORMALIZED_DIR = BASE_DIR / "data" / "normalized"
PREPARED_DIR = BASE_DIR / "data" / "prepared"

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def verify_gsm8k_splits():
    """Verify GSM8K split integrity"""
    print("="*80)
    print("GSM8K SPLIT VERIFICATION")
    print("="*80)
    
    # Load original normalized splits
    gsm8k_train = load_jsonl(NORMALIZED_DIR / "gsm8k_train.jsonl")
    gsm8k_test = load_jsonl(NORMALIZED_DIR / "gsm8k_test.jsonl")
    
    print(f"\nOriginal GSM8K Splits:")
    print(f"  Train: {len(gsm8k_train)} records")
    print(f"  Test: {len(gsm8k_test)} records")
    
    # Verify no overlap between train and test
    train_ids = set()
    for r in gsm8k_train:
        train_ids.add(r['provenance']['original_record_id'])
    
    test_ids = set()
    for r in gsm8k_test:
        test_ids.add(r['provenance']['original_record_id'])
    
    overlap = train_ids & test_ids
    print(f"\nOverlap between train and test: {len(overlap)}")
    print(f"Status: {'PASS' if len(overlap) == 0 else 'FAIL'}")
    
    # Load prepared Core-03 splits
    core03_train = load_jsonl(PREPARED_DIR / "core03_math_train.jsonl")
    core03_val = load_jsonl(PREPARED_DIR / "core03_math_val.jsonl")
    core03_test = load_jsonl(PREPARED_DIR / "core03_math_test.jsonl")
    
    print(f"\nPrepared Core-03 Splits:")
    print(f"  Train: {len(core03_train)} records")
    print(f"  Val: {len(core03_val)} records")
    print(f"  Test: {len(core03_test)} records")
    
    # Verify prepared splits only use GSM8K train
    core03_train_ids = set()
    for r in core03_train:
        core03_train_ids.add(r['provenance']['original_record_id'])
    
    core03_val_ids = set()
    for r in core03_val:
        core03_val_ids.add(r['provenance']['original_record_id'])
    
    core03_test_ids = set()
    for r in core03_test:
        core03_test_ids.add(r['provenance']['original_record_id'])
    
    # Check if any prepared split uses GSM8K test
    test_leak = (core03_train_ids & test_ids) | (core03_val_ids & test_ids) | (core03_test_ids & test_ids)
    print(f"\nGSM8K test leakage into prepared splits: {len(test_leak)}")
    print(f"Status: {'PASS' if len(test_leak) == 0 else 'FAIL'}")
    
    # Verify split ratios
    total = len(core03_train) + len(core03_val) + len(core03_test)
    train_ratio = len(core03_train) / total
    val_ratio = len(core03_val) / total
    test_ratio = len(core03_test) / total
    
    print(f"\nSplit Ratios:")
    print(f"  Train: {train_ratio:.1%} (target: 80%)")
    print(f"  Val: {val_ratio:.1%} (target: 10%)")
    print(f"  Test: {test_ratio:.1%} (target: 10%)")
    
    # Verify step-by-step solutions
    print(f"\nStep-by-Step Solution Verification:")
    step_count = 0
    for r in core03_train[:100]:  # Sample first 100
        for m in r['messages']:
            if m['role'] == 'assistant':
                if '<<' in m['content'] and '>>' in m['content']:
                    step_count += 1
                break
    
    print(f"  Records with step notation (<<...>>): {step_count}/100")
    print(f"  Status: {'PASS' if step_count > 0 else 'FAIL'}")
    
    # Verify numeric final answers
    print(f"\nNumeric Final Answer Verification:")
    answer_count = 0
    for r in core03_train[:100]:
        for m in r['messages']:
            if m['role'] == 'assistant':
                if '####' in m['content']:
                    answer_count += 1
                break
    
    print(f"  Records with #### notation: {answer_count}/100")
    print(f"  Status: {'PASS' if answer_count > 0 else 'FAIL'}")
    
    # Save verification report
    report = {
        'gsm8k_train_count': len(gsm8k_train),
        'gsm8k_test_count': len(gsm8k_test),
        'train_test_overlap': len(overlap),
        'train_test_leakage': len(test_leak),
        'core03_train_count': len(core03_train),
        'core03_val_count': len(core03_val),
        'core03_test_count': len(core03_test),
        'train_ratio': train_ratio,
        'val_ratio': val_ratio,
        'test_ratio': test_ratio,
        'step_notation_verified': step_count > 0,
        'answer_notation_verified': answer_count > 0,
        'overall_status': 'PASS' if len(overlap) == 0 and len(test_leak) == 0 else 'FAIL'
    }
    
    report_path = BASE_DIR / "data" / "reports" / "gsm8k_split_verification.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nVerification report saved to: {report_path}")
    
    return report

def main():
    verify_gsm8k_splits()

if __name__ == "__main__":
    main()
