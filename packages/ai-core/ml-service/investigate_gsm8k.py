#!/usr/bin/env python3
"""
GSM8K Dataset Structure Investigation
Investigate why test records appear in train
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

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def investigate_gsm8k():
    """Investigate GSM8K dataset structure"""
    print("="*80)
    print("GSM8K DATASET STRUCTURE INVESTIGATION")
    print("="*80)
    
    # Load normalized splits
    gsm8k_train = load_jsonl(NORMALIZED_DIR / "gsm8k_train.jsonl")
    gsm8k_test = load_jsonl(NORMALIZED_DIR / "gsm8k_test.jsonl")
    
    print(f"\nGSM8K Train: {len(gsm8k_train)} records")
    print(f"GSM8K Test: {len(gsm8k_test)} records")
    
    # Check ID ranges
    train_ids = [r['provenance']['original_record_id'] for r in gsm8k_train]
    test_ids = [r['provenance']['original_record_id'] for r in gsm8k_test]
    
    print(f"\nTrain ID range: {min(train_ids)} to {max(train_ids)}")
    print(f"Test ID range: {min(test_ids)} to {max(test_ids)}")
    
    # Check if IDs are overlapping
    train_id_set = set(train_ids)
    test_id_set = set(test_ids)
    
    overlap = train_id_set & test_id_set
    print(f"\nID overlap: {len(overlap)}")
    
    if overlap:
        print(f"Overlapping IDs: {sorted(list(overlap))[:10]}...")
    
    # Check if this is an indexing issue
    print(f"\nChecking if this is sequential indexing...")
    print(f"Train IDs are sequential: {train_ids == list(range(len(train_ids)))}")
    print(f"Test IDs are sequential: {test_ids == list(range(len(test_ids)))}")
    
    # The issue: GSM8K train has IDs 0-7472, test has IDs 0-1318
    # This means I used the same indexing for both splits!
    # The correct approach is to check actual question content
    
    print(f"\n\nACTUAL VERIFICATION BY CONTENT:")
    
    # Extract questions
    train_questions = {}
    for r in gsm8k_train:
        for m in r['messages']:
            if m['role'] == 'user':
                train_questions[m['content']] = r['provenance']['original_record_id']
                break
    
    test_questions = {}
    for r in gsm8k_test:
        for m in r['messages']:
            if m['role'] == 'user':
                test_questions[m['content']] = r['provenance']['original_record_id']
                break
    
    # Check content overlap
    train_content_set = set(train_questions.keys())
    test_content_set = set(test_questions.keys())
    
    content_overlap = train_content_set & test_content_set
    print(f"Content overlap: {len(content_overlap)}")
    print(f"Status: {'PASS' if len(content_overlap) == 0 else 'FAIL'}")
    
    if len(content_overlap) == 0:
        print(f"\n✅ NO ACTUAL CONTENT LEAKAGE")
        print(f"The ID overlap was due to sequential indexing, not actual data leakage.")
        print(f"Train and test splits are truly separate by content.")
    
    return len(content_overlap) == 0

def main():
    success = investigate_gsm8k()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
