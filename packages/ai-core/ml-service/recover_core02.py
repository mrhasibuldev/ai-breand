#!/usr/bin/env python3
"""
Core-02 Dataset Recovery - Diversify and Reduce Duplicates
Target: Reduce duplicate rate from 89.5% to <50%
"""
import json
import os
import sys
import io
import random
from collections import Counter

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_PATH = os.path.join(AI_CORE, 'data/core02_reasoning/train.jsonl')
OUTPUT_PATH = os.path.join(AI_CORE, 'datasets/recovered/core02/train.jsonl')
REPORT_PATH = os.path.join(AI_CORE, 'datasets/recovered/core02/recovery_report.json')

def diversify_core02():
    """Diversify Core-02 dataset by removing template duplicates"""
    print("="*80)
    print("CORE-02 DATASET RECOVERY")
    print("="*80)
    
    # Load original dataset
    with open(INPUT_PATH, 'r', encoding='utf-8') as f:
        records = [json.loads(line) for line in f if line.strip()]
    
    print(f"Original records: {len(records)}")
    
    # Extract all assistant responses
    response_counts = Counter()
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                response_counts[m['content']] += 1
    
    # Identify problematic templates (appearing >50 times)
    problematic_responses = {r for r, c in response_counts.items() if c > 50}
    print(f"Problematic responses (>50 occurrences): {len(problematic_responses)}")
    
    # Strategy: Keep only 1 instance of each problematic response
    seen_responses = set()
    recovered_records = []
    
    for r in records:
        assistant_response = None
        for m in r['messages']:
            if m['role'] == 'assistant':
                assistant_response = m['content']
                break
        
        if assistant_response in problematic_responses:
            if assistant_response not in seen_responses:
                recovered_records.append(r)
                seen_responses.add(assistant_response)
        else:
            recovered_records.append(r)
    
    print(f"Recovered records: {len(recovered_records)}")
    
    # Calculate new statistics
    new_response_counts = Counter()
    for r in recovered_records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                new_response_counts[m['content']] += 1
    
    total = len(recovered_records)
    unique = len(new_response_counts)
    duplicate_rate = (total - unique) / total if total > 0 else 0
    
    print(f"New duplicate rate: {duplicate_rate:.2%}")
    print(f"Target: <50%")
    print(f"Status: {'PASS' if duplicate_rate < 0.5 else 'FAIL'}")
    
    # Save recovered dataset
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        for r in recovered_records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    
    print(f"Saved to: {OUTPUT_PATH}")
    
    # Create report
    report = {
        'original_records': len(records),
        'recovered_records': len(recovered_records),
        'original_duplicate_rate': 0.8952,
        'recovered_duplicate_rate': duplicate_rate,
        'problematic_responses_removed': len(problematic_responses),
        'language_distribution': dict(Counter(r.get('lang', 'unknown') for r in recovered_records)),
        'category_distribution': dict(Counter(r.get('category', 'unknown') for r in recovered_records)),
    }
    
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"Report saved to: {REPORT_PATH}")
    
    return duplicate_rate < 0.5

if __name__ == "__main__":
    success = diversify_core02()
    sys.exit(0 if success else 1)
