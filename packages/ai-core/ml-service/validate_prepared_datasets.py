#!/usr/bin/env python3
"""
Quality Validation for Prepared Datasets
Run quality gates on Core-02, Core-03, Core-04 prepared datasets
"""
import json
import os
import sys
import io
from pathlib import Path
from collections import Counter

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
PREPARED_DIR = BASE_DIR / "data" / "prepared"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def validate_dataset(train_path, val_path, test_path, dataset_name):
    """Validate a prepared dataset"""
    print("="*80)
    print(f"VALIDATING: {dataset_name}")
    print("="*80)
    
    # Load splits
    train = load_jsonl(train_path)
    val = load_jsonl(val_path)
    test = load_jsonl(test_path)
    
    print(f"Train: {len(train)} records")
    print(f"Val: {len(val)} records")
    print(f"Test: {len(test)} records")
    
    all_records = train + val + test
    
    # Extract responses
    responses = []
    for r in all_records:
        for m in r['messages']:
            if m['role'] == 'assistant':
                responses.append(m['content'])
    
    # Duplicate rate
    response_counts = Counter(responses)
    total = len(responses)
    unique = len(response_counts)
    duplicate_rate = (total - unique) / total if total > 0 else 0
    
    # Numeric-only rate
    numeric_count = sum(1 for r in responses if r.strip().replace('.', '').replace(',', '').isdigit())
    numeric_rate = numeric_count / total if total > 0 else 0
    
    # Language distribution
    lang_counts = Counter(r.get('lang', 'unknown') for r in all_records)
    
    # Category distribution
    cat_counts = Counter(r.get('category', 'unknown') for r in all_records)
    
    # Dominance
    if response_counts:
        top_response_count = response_counts.most_common(1)[0][1]
        dominance_rate = top_response_count / total
    else:
        dominance_rate = 0
    
    # Provenance completeness
    complete = sum(1 for r in all_records if 'provenance' in r and 'source' in r['provenance'])
    completeness_rate = complete / len(all_records) if all_records else 0
    
    # Quality gates
    gates = {
        'duplicate_rate_low': duplicate_rate < 0.5,
        'numeric_rate_low': numeric_rate < 0.3,
        'language_diverse': len(lang_counts) >= 2,
        'category_diverse': len(cat_counts) >= 3,
        'dominance_rate_low': dominance_rate < 0.05,
        'provenance_complete': completeness_rate > 0.95,
    }
    
    overall_status = 'PASS' if all(gates.values()) else 'FAIL'
    
    # Print results
    print(f"\nDuplicate rate: {duplicate_rate:.2%} (target: <50%) - {'PASS' if gates['duplicate_rate_low'] else 'FAIL'}")
    print(f"Numeric-only rate: {numeric_rate:.2%} (target: <30%) - {'PASS' if gates['numeric_rate_low'] else 'FAIL'}")
    print(f"Language diversity: {len(lang_counts)} (target: >=2) - {'PASS' if gates['language_diverse'] else 'FAIL'}")
    print(f"Category diversity: {len(cat_counts)} (target: >=3) - {'PASS' if gates['category_diverse'] else 'FAIL'}")
    print(f"Dominance rate: {dominance_rate:.2%} (target: <5%) - {'PASS' if gates['dominance_rate_low'] else 'FAIL'}")
    print(f"Provenance completeness: {completeness_rate:.2%} (target: >95%) - {'PASS' if gates['provenance_complete'] else 'FAIL'}")
    print(f"\nOverall status: {overall_status}")
    
    print(f"\nLanguage distribution:")
    for lang, count in lang_counts.items():
        print(f"  {lang}: {count}")
    
    print(f"\nCategory distribution:")
    for cat, count in cat_counts.items():
        print(f"  {cat}: {count}")
    
    # Save report
    report = {
        'dataset': dataset_name,
        'total_records': len(all_records),
        'train_records': len(train),
        'val_records': len(val),
        'test_records': len(test),
        'duplicate_rate': duplicate_rate,
        'numeric_rate': numeric_rate,
        'language_distribution': dict(lang_counts),
        'category_distribution': dict(cat_counts),
        'dominance_rate': dominance_rate,
        'provenance_completeness': completeness_rate,
        'quality_gates': gates,
        'overall_status': overall_status
    }
    
    report_path = REPORTS_DIR / f"{dataset_name}_quality_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nReport saved to: {report_path}")
    
    return report

def main():
    print("="*80)
    print("NEXUSAI DATASET QUALITY VALIDATION")
    print("="*80)
    
    results = {}
    
    # Validate Core-02
    try:
        results['core02'] = validate_dataset(
            PREPARED_DIR / "core02_reasoning_train.jsonl",
            PREPARED_DIR / "core02_reasoning_val.jsonl",
            PREPARED_DIR / "core02_reasoning_test.jsonl",
            "core02_reasoning"
        )
    except Exception as e:
        print(f"Core-02 validation failed: {e}")
        results['core02'] = {'overall_status': 'ERROR'}
    
    # Validate Core-03
    try:
        results['core03'] = validate_dataset(
            PREPARED_DIR / "core03_math_train.jsonl",
            PREPARED_DIR / "core03_math_val.jsonl",
            PREPARED_DIR / "core03_math_test.jsonl",
            "core03_math"
        )
    except Exception as e:
        print(f"Core-03 validation failed: {e}")
        results['core03'] = {'overall_status': 'ERROR'}
    
    # Validate Core-04
    try:
        results['core04'] = validate_dataset(
            PREPARED_DIR / "core04_knowledge_train.jsonl",
            PREPARED_DIR / "core04_knowledge_val.jsonl",
            PREPARED_DIR / "core04_knowledge_test.jsonl",
            "core04_knowledge"
        )
    except Exception as e:
        print(f"Core-04 validation failed: {e}")
        results['core04'] = {'overall_status': 'ERROR'}
    
    # Overall summary
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)
    for name, report in results.items():
        status = report.get('overall_status', 'UNKNOWN')
        print(f"{name}: {status}")
    
    # Save overall summary
    summary_path = REPORTS_DIR / "validation_summary.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nOverall summary saved to: {summary_path}")

if __name__ == "__main__":
    main()
