#!/usr/bin/env python3
"""
Dataset Quality Gates
Validate datasets against quality criteria
"""
import json
import os
import sys
import io
from collections import Counter

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def validate_dataset(jsonl_path, dataset_name):
    """Validate dataset against quality gates"""
    print(f"\n{'='*80}")
    print(f"DATASET VALIDATION: {dataset_name}")
    print(f"{'='*80}")
    
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        records = [json.loads(line) for line in f if line.strip()]
    
    # Extract statistics
    responses = []
    languages = []
    categories = []
    
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                responses.append(m['content'])
        languages.append(r.get('lang', 'unknown'))
        categories.append(r.get('category', 'unknown'))
    
    response_counts = Counter(responses)
    total = len(responses)
    unique = len(response_counts)
    
    # Quality metrics
    duplicate_rate = (total - unique) / total if total > 0 else 0
    numeric_rate = sum(1 for r in responses if r.strip().replace('.', '').replace(',', '').isdigit()) / total if total > 0 else 0
    empty_rate = sum(1 for r in responses if not r or not r.strip()) / total if total > 0 else 0
    
    # Dominance
    if response_counts:
        top_response_count = response_counts.most_common(1)[0][1]
        dominance_rate = top_response_count / total
    else:
        dominance_rate = 0
    
    # Language balance
    lang_counts = Counter(languages)
    lang_balance = len(lang_counts) / len(languages) if languages else 0
    
    # Category balance
    cat_counts = Counter(categories)
    cat_balance = len(cat_counts) / len(categories) if categories else 0
    
    results = {
        'dataset': dataset_name,
        'total_records': len(records),
        'total_responses': total,
        'unique_responses': unique,
        'duplicate_rate': duplicate_rate,
        'numeric_rate': numeric_rate,
        'empty_rate': empty_rate,
        'dominance_rate': dominance_rate,
        'language_balance': lang_balance,
        'category_balance': cat_balance,
        'language_distribution': dict(lang_counts),
        'category_distribution': dict(cat_counts),
    }
    
    # Quality gates
    gates = {
        'duplicate_rate_low': duplicate_rate < 0.5,
        'numeric_rate_low': numeric_rate < 0.3,
        'empty_rate_low': empty_rate < 0.01,
        'dominance_rate_low': dominance_rate < 0.05,
        'language_diverse': len(lang_counts) >= 2,
        'category_diverse': len(cat_counts) >= 3,
    }
    
    results['quality_gates'] = gates
    results['overall_status'] = 'PASS' if all(gates.values()) else 'FAIL'
    
    # Print results
    print(f"Total records: {results['total_records']}")
    print(f"Duplicate rate: {duplicate_rate:.2%} (target: <50%) - {'PASS' if gates['duplicate_rate_low'] else 'FAIL'}")
    print(f"Numeric-only rate: {numeric_rate:.2%} (target: <30%) - {'PASS' if gates['numeric_rate_low'] else 'FAIL'}")
    print(f"Empty rate: {empty_rate:.2%} (target: <1%) - {'PASS' if gates['empty_rate_low'] else 'FAIL'}")
    print(f"Dominance rate: {dominance_rate:.2%} (target: <5%) - {'PASS' if gates['dominance_rate_low'] else 'FAIL'}")
    print(f"Language diversity: {len(lang_counts)} (target: >=2) - {'PASS' if gates['language_diverse'] else 'FAIL'}")
    print(f"Category diversity: {len(cat_counts)} (target: >=3) - {'PASS' if gates['category_diverse'] else 'FAIL'}")
    print(f"\nOverall status: {results['overall_status']}")
    
    return results

def main():
    print("="*80)
    print("DATASET QUALITY GATES")
    print("="*80)
    
    datasets = {
        'Core-02 (Original)': os.path.join(AI_CORE, 'data/core02_reasoning/train.jsonl'),
        'Core-03 (Original)': os.path.join(AI_CORE, 'data/core03_math/train.jsonl'),
        'Core-04 (Original)': os.path.join(AI_CORE, 'data/core04_knowledge/train.jsonl'),
        'Core-02 (Recovered)': os.path.join(AI_CORE, 'datasets/recovered/core02/train.jsonl'),
        'Core-03 (Recovered)': os.path.join(AI_CORE, 'datasets/recovered/core03/train.jsonl'),
        'Core-04 (Recovered)': os.path.join(AI_CORE, 'datasets/recovered/core04/train.jsonl'),
    }
    
    all_results = {}
    for name, path in datasets.items():
        if os.path.exists(path):
            results = validate_dataset(path, name)
            all_results[name] = results
        else:
            print(f"\n{name}: NOT FOUND - {path}")
            all_results[name] = {'status': 'NOT_FOUND'}
    
    # Save overall report
    report_path = os.path.join(AI_CORE, 'datasets/recovered/quality_gates_report.json')
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*80}")
    print("QUALITY GATES REPORT SAVED")
    print(f"{'='*80}")
    print(f"Report: {report_path}")
    
    # Summary
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    for name, results in all_results.items():
        status = results.get('overall_status', results.get('status', 'UNKNOWN'))
        print(f"{name}: {status}")

if __name__ == "__main__":
    main()
