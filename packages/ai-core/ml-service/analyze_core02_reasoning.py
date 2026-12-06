#!/usr/bin/env python3
"""
Core-02 Reasoning Suitability Analysis
Categorize BongChat records into actual reasoning vs ordinary QA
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

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def classify_reasoning(record):
    """
    Classify a record into reasoning vs ordinary QA
    Returns: category, justification
    """
    user_content = ""
    assistant_content = ""
    
    for m in record['messages']:
        if m['role'] == 'user':
            user_content = m['content']
        elif m['role'] == 'assistant':
            assistant_content = m['content']
    
    user_lower = user_content.lower()
    assistant_lower = assistant_content.lower()
    
    # Reasoning indicators
    reasoning_keywords = [
        'why', 'how', 'because', 'reason', 'since', 'therefore', 'thus',
        'conclude', 'deduce', 'infer', 'logic', 'step', 'first', 'then', 'finally',
        'কেন', 'কিভাবে', 'কারণ', 'তাই', 'তাইতে', 'প্রথম', 'তারপর', 'শেষ'
    ]
    
    # Planning indicators
    planning_keywords = [
        'step', 'plan', 'first', 'then', 'next', 'finally', 'sequence',
        'ধাপ', 'পরিকল্পনা', 'প্রথম', 'তারপর', 'শেষ'
    ]
    
    # Comparison indicators
    comparison_keywords = [
        'compare', 'difference', 'better', 'worse', 'similar', 'versus',
        'তুলনা', 'পার্থক্য', 'ভাল', 'খারাপ'
    ]
    
    # Deduction indicators
    deduction_keywords = [
        'if', 'then', 'implies', 'conclude', 'must', 'cannot',
        'যদি', 'তবে', 'অবশ্যই', 'পারবে না'
    ]
    
    # Check for reasoning
    has_reasoning = any(kw in user_lower or kw in assistant_lower for kw in reasoning_keywords)
    has_planning = any(kw in user_lower or kw in assistant_lower for kw in planning_keywords)
    has_comparison = any(kw in user_lower or kw in assistant_lower for kw in comparison_keywords)
    has_deduction = any(kw in user_lower or kw in assistant_lower for kw in deduction_keywords)
    
    # Check if it's ordinary factual QA
    factual_patterns = [
        'what is', 'what are', 'who is', 'who are', 'where is', 'where are',
        'কী', 'কারা', 'কোথায়', 'নাম কী'
    ]
    
    is_factual_qa = any(pattern in user_lower for pattern in factual_patterns)
    
    # Check response length (reasoning typically has longer explanations)
    is_short_answer = len(assistant_content) < 50
    
    # Classification
    if has_planning and 'step' in assistant_lower:
        return 'planning', 'Contains step-by-step planning'
    elif has_deduction:
        return 'deduction', 'Contains deductive logic'
    elif has_comparison:
        return 'comparison', 'Contains comparison'
    elif has_reasoning and not is_short_answer:
        return 'reasoning', 'Contains reasoning keywords and longer explanation'
    elif is_factual_qa and is_short_answer:
        return 'factual_qa', 'Short factual question-answer'
    elif is_factual_qa:
        return 'factual_qa', 'Factual question-answer'
    else:
        return 'general_instruction', 'General instruction following'

def analyze_core02_reasoning():
    """Analyze Core-02 reasoning dataset"""
    print("="*80)
    print("CORE-02 REASONING SUITABILITY ANALYSIS")
    print("="*80)
    
    # Load all Core-02 data
    train = load_jsonl(PREPARED_DIR / "core02_reasoning_train.jsonl")
    val = load_jsonl(PREPARED_DIR / "core02_reasoning_val.jsonl")
    test = load_jsonl(PREPARED_DIR / "core02_reasoning_test.jsonl")
    
    all_records = train + val + test
    print(f"\nTotal records: {len(all_records)}")
    
    # Classify each record
    categories = []
    justifications = []
    
    for record in all_records:
        category, justification = classify_reasoning(record)
        categories.append(category)
        justifications.append(justification)
    
    # Count categories
    cat_counts = Counter(categories)
    
    print(f"\nCategory Distribution:")
    for cat, count in cat_counts.items():
        print(f"  {cat}: {count} ({count/len(all_records)*100:.1f}%)")
    
    # Genuine reasoning categories
    genuine_reasoning = ['planning', 'deduction', 'comparison', 'reasoning']
    genuine_count = sum(cat_counts[cat] for cat in genuine_reasoning)
    genuine_pct = genuine_count / len(all_records) * 100
    
    print(f"\nGenuine Reasoning Examples: {genuine_count} ({genuine_pct:.1f}%)")
    print(f"Ordinary QA/Instruction: {len(all_records) - genuine_count} ({100-genuine_pct:.1f}%)")
    
    # Sample examination
    print(f"\nSample Records by Category:")
    samples_by_cat = {}
    for record, cat in zip(all_records[:20], categories[:20]):
        if cat not in samples_by_cat:
            samples_by_cat[cat] = []
        if len(samples_by_cat[cat]) < 2:
            user_content = ""
            for m in record['messages']:
                if m['role'] == 'user':
                    user_content = m['content']
            samples_by_cat[cat].append(user_content[:100])
    
    for cat, samples in samples_by_cat.items():
        print(f"\n  {cat}:")
        for sample in samples:
            print(f"    '{sample}...'")
    
    # Save report
    report = {
        'total_records': len(all_records),
        'category_distribution': dict(cat_counts),
        'genuine_reasoning_count': genuine_count,
        'genuine_reasoning_percentage': genuine_pct,
        'ordinary_qa_count': len(all_records) - genuine_count,
        'ordinary_qa_percentage': 100 - genuine_pct,
        'classification': {
            'planning': cat_counts.get('planning', 0),
            'deduction': cat_counts.get('deduction', 0),
            'comparison': cat_counts.get('comparison', 0),
            'reasoning': cat_counts.get('reasoning', 0),
            'factual_qa': cat_counts.get('factual_qa', 0),
            'general_instruction': cat_counts.get('general_instruction', 0)
        }
    }
    
    report_path = BASE_DIR / "data" / "reports" / "core02_reasoning_classification.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nClassification report saved to: {report_path}")
    
    return report

def main():
    analyze_core02_reasoning()

if __name__ == "__main__":
    main()
