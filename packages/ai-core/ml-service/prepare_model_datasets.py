#!/usr/bin/env python3
"""
Model-Specific Dataset Preparation
Prepare Core-02, Core-03, Core-04 datasets from normalized sources
"""
import json
import os
import sys
import io
import random
from pathlib import Path
from collections import Counter

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
NORMALIZED_DIR = BASE_DIR / "data" / "normalized"
OUTPUT_DIR = BASE_DIR / "data" / "prepared"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_jsonl(path):
    """Load JSONL file"""
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]

def save_jsonl(records, path):
    """Save records to JSONL"""
    with open(path, 'w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

def prepare_core03_math():
    """Prepare Core-03 math dataset from GSM8K"""
    print("="*80)
    print("PREPARING CORE-03 MATH DATASET")
    print("="*80)
    
    # Load GSM8K train
    gsm8k_train = load_jsonl(NORMALIZED_DIR / "gsm8k_train.jsonl")
    print(f"GSM8K train: {len(gsm8k_train)} records")
    
    # Load project Core-03 data
    project_core03_path = BASE_DIR / "packages" / "ai-core" / "data" / "core03_math" / "train.jsonl"
    if project_core03_path.exists():
        project_core03 = load_jsonl(project_core03_path)
        print(f"Project Core-03: {len(project_core03)} records")
    else:
        project_core03 = []
        print(f"Project Core-03: Not found at {project_core03_path}")
    
    # Filter project data for non-numeric-only responses
    filtered_project = []
    for r in project_core03:
        for m in r['messages']:
            if m['role'] == 'assistant':
                content = m['content'].strip()
                # Keep if not numeric-only
                if not content.replace('.', '').replace(',', '').isdigit():
                    filtered_project.append(r)
                break
    
    print(f"Filtered project data: {len(filtered_project)} records (non-numeric-only)")
    
    # Combine GSM8K + filtered project data
    combined = gsm8k_train + filtered_project
    print(f"Combined: {len(combined)} records")
    
    # Shuffle
    random.shuffle(combined)
    
    # Train/validation/test split (80/10/10)
    total = len(combined)
    train_end = int(total * 0.8)
    val_end = train_end + int(total * 0.1)
    
    train = combined[:train_end]
    val = combined[train_end:val_end]
    test = combined[val_end:]
    
    # Save
    train_path = OUTPUT_DIR / "core03_math_train.jsonl"
    val_path = OUTPUT_DIR / "core03_math_val.jsonl"
    test_path = OUTPUT_DIR / "core03_math_test.jsonl"
    
    save_jsonl(train, train_path)
    save_jsonl(val, val_path)
    save_jsonl(test, test_path)
    
    print(f"✅ Core-03 math dataset prepared")
    print(f"   Train: {len(train)} -> {train_path}")
    print(f"   Val: {len(val)} -> {val_path}")
    print(f"   Test: {len(test)} -> {test_path}")
    
    return True

def prepare_core02_reasoning():
    """Prepare Core-02 reasoning dataset from BongChat"""
    print("\n" + "="*80)
    print("PREPARING CORE-02 REASONING DATASET")
    print("="*80)
    
    # Load BongChat
    bongchat = load_jsonl(NORMALIZED_DIR / "bongchat_10k.jsonl")
    print(f"BongChat: {len(bongchat)} records")
    
    # Filter for reasoning-related categories
    reasoning_categories = ['qa', 'explain']
    filtered = [r for r in bongchat if r['category'] in reasoning_categories]
    
    print(f"Reasoning-related: {len(filtered)} records")
    
    # Shuffle
    random.shuffle(filtered)
    
    # Train/validation/test split (80/10/10)
    total = len(filtered)
    train_end = int(total * 0.8)
    val_end = train_end + int(total * 0.1)
    
    train = filtered[:train_end]
    val = filtered[train_end:val_end]
    test = filtered[val_end:]
    
    # Save
    train_path = OUTPUT_DIR / "core02_reasoning_train.jsonl"
    val_path = OUTPUT_DIR / "core02_reasoning_val.jsonl"
    test_path = OUTPUT_DIR / "core02_reasoning_test.jsonl"
    
    save_jsonl(train, train_path)
    save_jsonl(val, val_path)
    save_jsonl(test, test_path)
    
    print(f"✅ Core-02 reasoning dataset prepared")
    print(f"   Train: {len(train)} -> {train_path}")
    print(f"   Val: {len(val)} -> {val_path}")
    print(f"   Test: {len(test)} -> {test_path}")
    
    return True

def prepare_core04_knowledge():
    """Prepare Core-04 knowledge dataset from BongChat"""
    print("\n" + "="*80)
    print("PREPARING CORE-04 KNOWLEDGE DATASET")
    print("="*80)
    
    # Load BongChat
    bongchat = load_jsonl(NORMALIZED_DIR / "bongchat_10k.jsonl")
    print(f"BongChat: {len(bongchat)} records")
    
    # Use all categories for knowledge/conversation
    print(f"Using all categories for knowledge/conversation")
    
    # Shuffle
    random.shuffle(bongchat)
    
    # Train/validation/test split (80/10/10)
    total = len(bongchat)
    train_end = int(total * 0.8)
    val_end = train_end + int(total * 0.1)
    
    train = bongchat[:train_end]
    val = bongchat[train_end:val_end]
    test = bongchat[val_end:]
    
    # Save
    train_path = OUTPUT_DIR / "core04_knowledge_train.jsonl"
    val_path = OUTPUT_DIR / "core04_knowledge_val.jsonl"
    test_path = OUTPUT_DIR / "core04_knowledge_test.jsonl"
    
    save_jsonl(train, train_path)
    save_jsonl(val, val_path)
    save_jsonl(test, test_path)
    
    print(f"✅ Core-04 knowledge dataset prepared")
    print(f"   Train: {len(train)} -> {train_path}")
    print(f"   Val: {len(val)} -> {val_path}")
    print(f"   Test: {len(test)} -> {test_path}")
    
    return True

def main():
    print("="*80)
    print("NEXUSAI MODEL-SPECIFIC DATASET PREPARATION")
    print("="*80)
    print(f"Output directory: {OUTPUT_DIR}")
    
    results = {}
    
    # Prepare Core-03
    results['core03'] = prepare_core03_math()
    
    # Prepare Core-02
    results['core02'] = prepare_core02_reasoning()
    
    # Prepare Core-04
    results['core04'] = prepare_core04_knowledge()
    
    # Summary
    print("\n" + "="*80)
    print("PREPARATION SUMMARY")
    print("="*80)
    for name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{name}: {status}")

if __name__ == "__main__":
    main()
