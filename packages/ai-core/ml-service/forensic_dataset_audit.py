#!/usr/bin/env python3
"""
Comprehensive Dataset Forensic Audit
Verify actual file contents, counts, and quality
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
NORMALIZED_DIR = BASE_DIR / "data" / "normalized"
REPORTS_DIR = BASE_DIR / "data" / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def compute_checksum(path):
    """Compute SHA-256 checksum"""
    import hashlib
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256.update(chunk)
    return sha256.hexdigest()

def analyze_dataset(train_path, val_path, test_path, dataset_name):
    """Comprehensive dataset analysis"""
    print("="*80)
    print(f"FORENSIC AUDIT: {dataset_name}")
    print("="*80)
    
    # Load splits
    train = load_jsonl(train_path)
    val = load_jsonl(val_path)
    test = load_jsonl(test_path)
    
    # Compute checksums
    train_checksum = compute_checksum(train_path)
    val_checksum = compute_checksum(val_path)
    test_checksum = compute_checksum(test_path)
    
    print(f"\nFile Checksums:")
    print(f"  Train SHA-256: {train_checksum[:16]}...")
    print(f"  Val SHA-256: {val_checksum[:16]}...")
    print(f"  Test SHA-256: {test_checksum[:16]}...")
    
    print(f"\nRecord Counts:")
    print(f"  Train: {len(train)}")
    print(f"  Val: {len(val)}")
    print(f"  Test: {len(test)}")
    print(f"  Total: {len(train) + len(val) + len(test)}")
    
    all_records = train + val + test
    
    # Extract questions and responses
    questions = []
    responses = []
    qa_pairs = []
    
    for r in all_records:
        user_content = None
        assistant_content = None
        for m in r['messages']:
            if m['role'] == 'user':
                user_content = m['content']
            elif m['role'] == 'assistant':
                assistant_content = m['content']
        
        if user_content and assistant_content:
            questions.append(user_content)
            responses.append(assistant_content)
            qa_pairs.append((user_content, assistant_content))
    
    # Unique counts
    unique_questions = len(set(questions))
    unique_responses = len(set(responses))
    unique_pairs = len(set(qa_pairs))
    
    print(f"\nUniqueness Analysis:")
    print(f"  Total Q-A pairs: {len(qa_pairs)}")
    print(f"  Unique Q-A pairs: {unique_pairs}")
    print(f"  Duplicate Q-A pairs: {len(qa_pairs) - unique_pairs} ({(len(qa_pairs) - unique_pairs)/len(qa_pairs)*100:.2f}%)")
    print(f"  Unique questions: {unique_questions}")
    print(f"  Duplicate questions: {len(questions) - unique_questions} ({(len(questions) - unique_questions)/len(questions)*100:.2f}%)")
    print(f"  Unique responses: {unique_responses}")
    print(f"  Duplicate responses: {len(responses) - unique_responses} ({(len(responses) - unique_responses)/len(responses)*100:.2f}%)")
    
    # Response length distribution
    response_lengths = [len(r) for r in responses]
    if response_lengths:
        print(f"\nResponse Length Distribution:")
        print(f"  Min: {min(response_lengths)}")
        print(f"  Max: {max(response_lengths)}")
        print(f"  Avg: {sum(response_lengths)/len(response_lengths):.1f}")
        print(f"  Median: {sorted(response_lengths)[len(response_lengths)//2]}")
    
    # Language distribution
    lang_counts = Counter(r.get('lang', 'unknown') for r in all_records)
    print(f"\nLanguage Distribution:")
    for lang, count in lang_counts.items():
        print(f"  {lang}: {count} ({count/len(all_records)*100:.1f}%)")
    
    # Category distribution
    cat_counts = Counter(r.get('category', 'unknown') for r in all_records)
    print(f"\nCategory Distribution:")
    for cat, count in cat_counts.items():
        print(f"  {cat}: {count} ({count/len(all_records)*100:.1f}%)")
    
    # Source provenance
    sources = Counter()
    for r in all_records:
        if 'provenance' in r and 'source' in r['provenance']:
            sources[r['provenance']['source']] += 1
    
    print(f"\nSource Distribution:")
    for source, count in sources.items():
        print(f"  {source}: {count} ({count/len(all_records)*100:.1f}%)")
    
    # Provenance completeness
    complete = sum(1 for r in all_records if 'provenance' in r and 'source' in r['provenance'])
    print(f"\nProvenance Completeness:")
    print(f"  Complete: {complete}/{len(all_records)} ({complete/len(all_records)*100:.1f}%)")
    
    # Top duplicate responses
    response_counts = Counter(responses)
    if response_counts:
        print(f"\nTop 5 Most Common Responses:")
        for resp, count in response_counts.most_common(5):
            print(f"  {count}x: '{resp[:60]}...'")
    
    # Near-duplicate detection (simple substring overlap)
    print(f"\nNear-Duplicate Detection (50%+ overlap):")
    near_duplicates = 0
    for i in range(min(100, len(responses))):
        for j in range(i+1, min(100, len(responses))):
            resp1 = responses[i]
            resp2 = responses[j]
            if resp1 == resp2:
                continue
            # Check for 50% overlap
            words1 = set(resp1.split())
            words2 = set(resp2.split())
            if words1 and words2:
                overlap = len(words1 & words2) / max(len(words1), len(words2))
                if overlap >= 0.5:
                    near_duplicates += 1
    print(f"  Near-duplicates in first 100 samples: {near_duplicates}")
    
    # Save audit report
    audit_report = {
        'dataset': dataset_name,
        'train_count': len(train),
        'val_count': len(val),
        'test_count': len(test),
        'total_count': len(all_records),
        'train_checksum': train_checksum,
        'val_checksum': val_checksum,
        'test_checksum': test_checksum,
        'unique_qa_pairs': unique_pairs,
        'duplicate_qa_pairs': len(qa_pairs) - unique_pairs,
        'unique_questions': unique_questions,
        'duplicate_questions': len(questions) - unique_questions,
        'unique_responses': unique_responses,
        'duplicate_responses': len(responses) - unique_responses,
        'response_length_min': min(response_lengths) if response_lengths else 0,
        'response_length_max': max(response_lengths) if response_lengths else 0,
        'response_length_avg': sum(response_lengths)/len(response_lengths) if response_lengths else 0,
        'language_distribution': dict(lang_counts),
        'category_distribution': dict(cat_counts),
        'source_distribution': dict(sources),
        'provenance_completeness': complete/len(all_records) if all_records else 0,
        'top_responses': [(r[:100], c) for r, c in response_counts.most_common(5)]
    }
    
    audit_path = REPORTS_DIR / f"{dataset_name}_forensic_audit.json"
    with open(audit_path, 'w', encoding='utf-8') as f:
        json.dump(audit_report, f, indent=2, ensure_ascii=False)
    
    print(f"\nAudit report saved to: {audit_path}")
    
    return audit_report

def main():
    print("="*80)
    print("NEXUSAI COMPREHENSIVE DATASET FORENSIC AUDIT")
    print("="*80)
    
    reports = {}
    
    # Core-02
    try:
        reports['core02'] = analyze_dataset(
            PREPARED_DIR / "core02_reasoning_train.jsonl",
            PREPARED_DIR / "core02_reasoning_val.jsonl",
            PREPARED_DIR / "core02_reasoning_test.jsonl",
            "core02_reasoning"
        )
    except Exception as e:
        print(f"Core-02 audit failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Core-03
    try:
        reports['core03'] = analyze_dataset(
            PREPARED_DIR / "core03_math_train.jsonl",
            PREPARED_DIR / "core03_math_val.jsonl",
            PREPARED_DIR / "core03_math_test.jsonl",
            "core03_math"
        )
    except Exception as e:
        print(f"Core-03 audit failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Core-04
    try:
        reports['core04'] = analyze_dataset(
            PREPARED_DIR / "core04_knowledge_train.jsonl",
            PREPARED_DIR / "core04_knowledge_val.jsonl",
            PREPARED_DIR / "core04_knowledge_test.jsonl",
            "core04_knowledge"
        )
    except Exception as e:
        print(f"Core-04 audit failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Save overall summary
    summary_path = REPORTS_DIR / "forensic_audit_summary.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(reports, f, indent=2, ensure_ascii=False)
    
    print(f"\nOverall summary saved to: {summary_path}")

if __name__ == "__main__":
    main()
