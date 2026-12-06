#!/usr/bin/env python3
"""
Detailed Dataset Forensic Analysis
Verify and expand on previous findings
"""
import json
import os
import sys
import io
from collections import Counter
import hashlib

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def detailed_dataset_analysis(jsonl_path):
    """Comprehensive dataset analysis"""
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        records = [json.loads(line) for line in f if line.strip()]
    
    # Extract assistant responses
    responses = []
    questions = []
    languages = []
    categories = []
    
    for r in records:
        messages = r.get('messages', [])
        for m in messages:
            if m['role'] == 'user':
                questions.append(m['content'])
                languages.append(r.get('lang', 'unknown'))
                categories.append(r.get('category', 'unknown'))
            elif m['role'] == 'assistant':
                responses.append(m['content'])
    
    # Response statistics
    total = len(responses)
    unique = len(set(responses))
    response_counts = Counter(responses)
    
    # Exact duplicates
    duplicate_pairs = []
    seen = {}
    for i, r in enumerate(responses):
        if r in seen:
            duplicate_pairs.append((seen[r], i))
        else:
            seen[r] = i
    
    # Top repeated responses
    most_common = response_counts.most_common(30)
    
    # Response length distribution
    lengths = [len(r) for r in responses]
    avg_length = sum(lengths) / len(lengths) if lengths else 0
    
    # Language distribution
    lang_counts = Counter(languages)
    
    # Category distribution
    cat_counts = Counter(categories)
    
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
        'total_records': len(records),
        'total_responses': total,
        'unique_responses': unique,
        'duplicate_pairs': len(duplicate_pairs),
        'duplicate_rate': (total - unique) / total if total > 0 else 0,
        'numeric_rate': numeric_rate,
        'empty_rate': empty_rate,
        'dominance_rate': dominance_rate,
        'avg_response_length': avg_length,
        'most_common_30': most_common,
        'language_distribution': dict(lang_counts),
        'category_distribution': dict(cat_counts),
    }

def main():
    print("="*80)
    print("DETAILED DATASET FORENSIC ANALYSIS")
    print("="*80)
    
    datasets = {
        'Core-02': os.path.join(AI_CORE, 'data/core02_reasoning/train.jsonl'),
        'Core-03': os.path.join(AI_CORE, 'data/core03_math/train.jsonl'),
        'Core-04': os.path.join(AI_CORE, 'data/core04_knowledge/train.jsonl'),
    }
    
    results = {}
    for name, path in datasets.items():
        if os.path.exists(path):
            print(f"\n{name}:")
            stats = detailed_dataset_analysis(path)
            results[name] = stats
            
            print(f"  Total records: {stats['total_records']}")
            print(f"  Total responses: {stats['total_responses']}")
            print(f"  Unique responses: {stats['unique_responses']}")
            print(f"  Duplicate rate: {stats['duplicate_rate']:.2%}")
            print(f"  Numeric rate: {stats['numeric_rate']:.2%}")
            print(f"  Empty rate: {stats['empty_rate']:.2%}")
            print(f"  Dominance rate: {stats['dominance_rate']:.2%}")
            print(f"  Avg response length: {stats['avg_response_length']:.1f}")
            print(f"\n  Language distribution:")
            for lang, count in stats['language_distribution'].items():
                print(f"    {lang}: {count}")
            print(f"\n  Category distribution:")
            for cat, count in stats['category_distribution'].items():
                print(f"    {cat}: {count}")
            print(f"\n  Top 10 repeated responses:")
            for resp, count in stats['most_common_30'][:10]:
                print(f"    {count}x: '{resp[:60]}...'")
        else:
            print(f"\n{name}: NOT FOUND - {path}")
    
    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "detailed_forensic_results.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_path}")

if __name__ == "__main__":
    main()
