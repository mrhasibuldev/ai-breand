#!/usr/bin/env python3
"""
Automated Dataset Quality Gates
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

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def detect_duplicates(records):
    """Detect exact duplicate responses"""
    responses = []
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                responses.append(m['content'])
    
    response_counts = Counter(responses)
    total = len(responses)
    unique = len(response_counts)
    duplicate_rate = (total - unique) / total if total > 0 else 0
    
    return {
        'total_responses': total,
        'unique_responses': unique,
        'duplicate_rate': duplicate_rate,
        'most_common': response_counts.most_common(10)
    }

def detect_numeric_only(records):
    """Detect numeric-only responses"""
    numeric_count = 0
    total = 0
    
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                total += 1
                content = m['content'].strip()
                if content.replace('.', '').replace(',', '').isdigit():
                    numeric_count += 1
    
    numeric_rate = numeric_count / total if total > 0 else 0
    
    return {
        'total_responses': total,
        'numeric_responses': numeric_count,
        'numeric_rate': numeric_rate
    }

def detect_language_distribution(records):
    """Detect language distribution"""
    lang_counts = Counter()
    for r in records:
        lang = r.get('lang', 'unknown')
        lang_counts[lang] += 1
    
    return {
        'language_distribution': dict(lang_counts),
        'language_diversity': len(lang_counts)
    }

def detect_category_distribution(records):
    """Detect category distribution"""
    cat_counts = Counter()
    for r in records:
        cat = r.get('category', 'unknown')
        cat_counts[cat] += 1
    
    return {
        'category_distribution': dict(cat_counts),
        'category_diversity': len(cat_counts)
    }

def detect_dominance(records):
    """Detect single-response dominance"""
    responses = []
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                responses.append(m['content'])
    
    response_counts = Counter(responses)
    if response_counts:
        top_response_count = response_counts.most_common(1)[0][1]
        dominance_rate = top_response_count / len(responses)
    else:
        dominance_rate = 0
    
    return {
        'top_response_count': top_response_count if response_counts else 0,
        'dominance_rate': dominance_rate
    }

def detect_empty_responses(records):
    """Detect empty responses"""
    empty_count = 0
    total = 0
    
    for r in records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                total += 1
                if not m['content'] or not m['content'].strip():
                    empty_count += 1
    
    empty_rate = empty_count / total if total > 0 else 0
    
    return {
        'total_responses': total,
        'empty_responses': empty_count,
        'empty_rate': empty_rate
    }

def detect_provenance_completeness(records):
    """Detect provenance completeness"""
    complete = 0
    incomplete = 0
    
    for r in records:
        if 'provenance' in r and 'source' in r['provenance'] and 'license' in r['provenance']:
            complete += 1
        else:
            incomplete += 1
    
    completeness_rate = complete / len(records) if records else 0
    
    return {
        'complete_provenance': complete,
        'incomplete_provenance': incomplete,
        'completeness_rate': completeness_rate
    }

def run_quality_gates(jsonl_path, dataset_name):
    """Run all quality gates"""
    print(f"\n{'='*80}")
    print(f"DATASET QUALITY GATES: {dataset_name}")
    print(f"{'='*80}")
    
    if not os.path.exists(jsonl_path):
        print(f"Dataset not found: {jsonl_path}")
        return {'status': 'NOT_FOUND'}
    
    records = load_jsonl(jsonl_path)
    print(f"Total records: {len(records)}")
    
    # Run all checks
    dup_stats = detect_duplicates(records)
    numeric_stats = detect_numeric_only(records)
    lang_stats = detect_language_distribution(records)
    cat_stats = detect_category_distribution(records)
    dom_stats = detect_dominance(records)
    empty_stats = detect_empty_responses(records)
    prov_stats = detect_provenance_completeness(records)
    
    # Quality gates
    gates = {
        'duplicate_rate_low': dup_stats['duplicate_rate'] < 0.5,
        'numeric_rate_low': numeric_stats['numeric_rate'] < 0.3,
        'language_diverse': lang_stats['language_diversity'] >= 2,
        'category_diverse': cat_stats['category_diversity'] >= 3,
        'dominance_rate_low': dom_stats['dominance_rate'] < 0.05,
        'empty_rate_low': empty_stats['empty_rate'] < 0.01,
        'provenance_complete': prov_stats['completeness_rate'] > 0.95,
    }
    
    # Print results
    print(f"\nDuplicate rate: {dup_stats['duplicate_rate']:.2%} (target: <50%) - {'PASS' if gates['duplicate_rate_low'] else 'FAIL'}")
    print(f"Numeric-only rate: {numeric_stats['numeric_rate']:.2%} (target: <30%) - {'PASS' if gates['numeric_rate_low'] else 'FAIL'}")
    print(f"Language diversity: {lang_stats['language_diversity']} (target: >=2) - {'PASS' if gates['language_diverse'] else 'FAIL'}")
    print(f"Category diversity: {cat_stats['category_diversity']} (target: >=3) - {'PASS' if gates['category_diverse'] else 'FAIL'}")
    print(f"Dominance rate: {dom_stats['dominance_rate']:.2%} (target: <5%) - {'PASS' if gates['dominance_rate_low'] else 'FAIL'}")
    print(f"Empty rate: {empty_stats['empty_rate']:.2%} (target: <1%) - {'PASS' if gates['empty_rate_low'] else 'FAIL'}")
    print(f"Provenance completeness: {prov_stats['completeness_rate']:.2%} (target: >95%) - {'PASS' if gates['provenance_complete'] else 'FAIL'}")
    
    overall_status = 'PASS' if all(gates.values()) else 'FAIL'
    print(f"\nOverall status: {overall_status}")
    
    results = {
        'dataset': dataset_name,
        'total_records': len(records),
        'duplicate_stats': dup_stats,
        'numeric_stats': numeric_stats,
        'language_stats': lang_stats,
        'category_stats': cat_stats,
        'dominance_stats': dom_stats,
        'empty_stats': empty_stats,
        'provenance_stats': prov_stats,
        'quality_gates': gates,
        'overall_status': overall_status
    }
    
    return results

def main():
    print("="*80)
    print("AUTOMATED DATASET QUALITY GATES")
    print("="*80)
    
    # Define datasets to check
    datasets = {
        'Core-02 (Original)': 'packages/ai-core/data/core02_reasoning/train.jsonl',
        'Core-03 (Original)': 'packages/ai-core/data/core03_math/train.jsonl',
        'Core-04 (Original)': 'packages/ai-core/data/core04_knowledge/train.jsonl',
    }
    
    all_results = {}
    for name, path in datasets.items():
        results = run_quality_gates(path, name)
        all_results[name] = results
    
    # Save results
    output_path = 'quality_gates_results.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*80}")
    print(f"Results saved to: {output_path}")
    print(f"{'='*80}")

if __name__ == "__main__":
    main()
