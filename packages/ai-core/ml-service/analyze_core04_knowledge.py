#!/usr/bin/env python3
"""
Core-04 Knowledge Suitability Analysis
Verify Bengali record quality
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

def analyze_core04_knowledge():
    """Analyze Core-04 knowledge dataset"""
    print("="*80)
    print("CORE-04 KNOWLEDGE SUITABILITY ANALYSIS")
    print("="*80)
    
    # Load all Core-04 data
    train = load_jsonl(PREPARED_DIR / "core04_knowledge_train.jsonl")
    val = load_jsonl(PREPARED_DIR / "core04_knowledge_val.jsonl")
    test = load_jsonl(PREPARED_DIR / "core04_knowledge_test.jsonl")
    
    all_records = train + val + test
    print(f"\nTotal records: {len(all_records)}")
    
    # Quality checks
    empty_questions = 0
    empty_responses = 0
    malformed = 0
    relevant = 0
    irrelevant = 0
    
    for r in all_records:
        user_content = ""
        assistant_content = ""
        
        for m in r['messages']:
            if m['role'] == 'user':
                user_content = m['content']
            elif m['role'] == 'assistant':
                assistant_content = m['content']
        
        # Check for empty
        if not user_content or not user_content.strip():
            empty_questions += 1
        if not assistant_content or not assistant_content.strip():
            empty_responses += 1
        
        # Check for malformed (only 1 message)
        if len(r['messages']) < 2:
            malformed += 1
        
        # Simple relevance check (response should be longer than question)
        if len(assistant_content) > len(user_content) * 0.5:
            relevant += 1
        else:
            irrelevant += 1
    
    print(f"\nQuality Checks:")
    print(f"  Empty questions: {empty_questions} ({empty_questions/len(all_records)*100:.1f}%)")
    print(f"  Empty responses: {empty_responses} ({empty_responses/len(all_records)*100:.1f}%)")
    print(f"  Malformed records: {malformed} ({malformed/len(all_records)*100:.1f}%)")
    print(f"  Relevant responses: {relevant} ({relevant/len(all_records)*100:.1f}%)")
    print(f"  Irrelevant responses: {irrelevant} ({irrelevant/len(all_records)*100:.1f}%)")
    
    # Bengali text quality check
    print(f"\nBengali Text Quality:")
    bengali_chars = 0
    total_chars = 0
    
    for r in all_records[:100]:
        for m in r['messages']:
            content = m['content']
            total_chars += len(content)
            # Count Bengali Unicode range (U+0980 to U+09FF)
            for char in content:
                if '\u0980' <= char <= '\u09FF':
                    bengali_chars += 1
    
    bengali_ratio = bengali_chars / total_chars if total_chars > 0 else 0
    print(f"  Bengali character ratio (sample): {bengali_ratio:.1%}")
    print(f"  Status: {'PASS' if bengali_ratio > 0.5 else 'FAIL'}")
    
    # English language gap
    english_count = sum(1 for r in all_records if r.get('lang') == 'en')
    print(f"\nEnglish language gap:")
    print(f"  English records: {english_count}")
    print(f"  Bengali records: {len(all_records) - english_count}")
    print(f"  Status: No English data available (expected)")
    
    # Template contamination check
    print(f"\nTemplate Contamination Check:")
    # Check for repeated patterns in user messages
    user_prefixes = Counter()
    for r in all_records:
        for m in r['messages']:
            if m['role'] == 'user':
                # First 20 chars
                prefix = m['content'][:20]
                user_prefixes[prefix] += 1
    
    most_common_prefix = user_prefixes.most_common(1)[0]
    prefix_dominance = most_common_prefix[1] / len(all_records)
    print(f"  Most common user prefix: '{most_common_prefix[0]}...' ({most_common_prefix[1]}x)")
    print(f"  Prefix dominance: {prefix_dominance:.1%}")
    print(f"  Status: {'PASS' if prefix_dominance < 0.1 else 'FAIL'}")
    
    # Save report
    report = {
        'total_records': len(all_records),
        'empty_questions': empty_questions,
        'empty_responses': empty_responses,
        'malformed': malformed,
        'relevant': relevant,
        'irrelevant': irrelevant,
        'bengali_ratio': bengali_ratio,
        'english_count': english_count,
        'template_dominance': prefix_dominance,
        'overall_status': 'PASS' if empty_questions == 0 and empty_responses == 0 and malformed == 0 else 'FAIL'
    }
    
    report_path = BASE_DIR / "data" / "reports" / "core04_knowledge_suitability.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nSuitability report saved to: {report_path}")
    
    return report

def main():
    analyze_core04_knowledge()

if __name__ == "__main__":
    main()
