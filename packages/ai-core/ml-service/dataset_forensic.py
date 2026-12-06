#!/usr/bin/env python3
"""
Dataset Forensic Analysis for Core-02 and Core-03
Check for response distribution, duplicates, and single-response dominance
"""
import json
import os
from collections import Counter

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def analyze_dataset(jsonl_path):
    """Analyze dataset for collapse patterns"""
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        records = [json.loads(line) for line in f if line.strip()]
    
    # Extract assistant responses
    responses = []
    for r in records:
        messages = r.get('messages', [])
        for m in messages:
            if m['role'] == 'assistant':
                responses.append(m['content'])
    
    # Statistics
    total = len(responses)
    unique = len(set(responses))
    duplicate_rate = (total - unique) / total if total > 0 else 0
    
    # Response frequency
    response_counts = Counter(responses)
    most_common = response_counts.most_common(10)
    
    # Numeric-only responses
    numeric_count = sum(1 for r in responses if r.strip().replace('.', '').replace(',', '').isdigit())
    numeric_rate = numeric_count / total if total > 0 else 0
    
    # Empty responses
    empty_count = sum(1 for r in responses if not r or not r.strip())
    empty_rate = empty_count / total if total > 0 else 0
    
    # Single-response dominance
    if most_common:
        top_response_count = most_common[0][1]
        dominance_rate = top_response_count / total
    else:
        dominance_rate = 0
    
    return {
        'total_responses': total,
        'unique_responses': unique,
        'duplicate_rate': duplicate_rate,
        'numeric_rate': numeric_rate,
        'empty_rate': empty_rate,
        'dominance_rate': dominance_rate,
        'most_common': most_common[:5],
    }

def main():
    print("="*80)
    print("DATASET FORENSIC ANALYSIS")
    print("="*80)
    
    # Core-02
    core02_path = os.path.join(AI_CORE, 'data/core02_reasoning/train.jsonl')
    if os.path.exists(core02_path):
        print("\nCore-02 Dataset:")
        stats = analyze_dataset(core02_path)
        for k, v in stats.items():
            print(f"  {k}: {v}")
    else:
        print(f"\nCore-02 dataset not found: {core02_path}")
    
    # Core-03
    core03_path = os.path.join(AI_CORE, 'data/core03_math/train.jsonl')
    if os.path.exists(core03_path):
        print("\nCore-03 Dataset:")
        stats = analyze_dataset(core03_path)
        for k, v in stats.items():
            print(f"  {k}: {v}")
    else:
        print(f"\nCore-03 dataset not found: {core03_path}")
    
    # Core-04
    core04_path = os.path.join(AI_CORE, 'data/core04_knowledge/train.jsonl')
    if os.path.exists(core04_path):
        print("\nCore-04 Dataset:")
        stats = analyze_dataset(core04_path)
        for k, v in stats.items():
            print(f"  {k}: {v}")
    else:
        print(f"\nCore-04 dataset not found: {core04_path}")

if __name__ == "__main__":
    main()
