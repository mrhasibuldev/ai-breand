#!/usr/bin/env python3
"""
Dataset Normalization Script
Convert external datasets to NexusAI JSONL schema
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
DATA_DIR = BASE_DIR / "data" / "external"
OUTPUT_DIR = BASE_DIR / "data" / "normalized"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def normalize_gsm8k():
    """Normalize GSM8K to NexusAI schema"""
    print("="*80)
    print("NORMALIZING GSM8K")
    print("="*80)
    
    try:
        from datasets import load_from_disk
        
        # Load GSM8K
        dataset_path = DATA_DIR / "gsm8k"
        print(f"Loading from {dataset_path}...")
        dataset = load_from_disk(str(dataset_path))
        
        normalized = []
        
        # Process train split
        for i, record in enumerate(dataset["train"]):
            messages = [
                {"role": "user", "content": record["question"]},
                {"role": "assistant", "content": record["answer"]}
            ]
            
            normalized.append({
                "messages": messages,
                "lang": "en",
                "category": "math",
                "sample_id": f"gsm8k_train_{i}",
                "conversation_id": f"gsm8k_train_{i}",
                "provenance": {
                    "source": "openai/gsm8k",
                    "license": "MIT",
                    "split": "train",
                    "original_record_id": str(i)
                }
            })
        
        # Process test split (preserve separately for benchmark)
        test_normalized = []
        for i, record in enumerate(dataset["test"]):
            messages = [
                {"role": "user", "content": record["question"]},
                {"role": "assistant", "content": record["answer"]}
            ]
            
            test_normalized.append({
                "messages": messages,
                "lang": "en",
                "category": "math",
                "sample_id": f"gsm8k_test_{i}",
                "conversation_id": f"gsm8k_test_{i}",
                "provenance": {
                    "source": "openai/gsm8k",
                    "license": "MIT",
                    "split": "test",
                    "original_record_id": str(i)
                }
            })
        
        # Save normalized data
        train_output = OUTPUT_DIR / "gsm8k_train.jsonl"
        test_output = OUTPUT_DIR / "gsm8k_test.jsonl"
        
        with open(train_output, 'w', encoding='utf-8') as f:
            for r in normalized:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        
        with open(test_output, 'w', encoding='utf-8') as f:
            for r in test_normalized:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        
        print(f"✅ GSM8K normalized successfully")
        print(f"   Train: {len(normalized)} records -> {train_output}")
        print(f"   Test: {len(test_normalized)} records -> {test_output}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to normalize GSM8K: {e}")
        import traceback
        traceback.print_exc()
        return False

def normalize_bongchat():
    """Normalize BongChat to NexusAI schema"""
    print("\n" + "="*80)
    print("NORMALIZING BONGCHAT")
    print("="*80)
    
    try:
        from datasets import load_from_disk
        
        # Load BongChat
        dataset_path = DATA_DIR / "bongchat"
        print(f"Loading from {dataset_path}...")
        dataset = load_from_disk(str(dataset_path))
        
        # Subsample to 10,000 records for initial use
        total_records = len(dataset["train"])
        sample_size = min(10000, total_records)
        
        print(f"Total records: {total_records}")
        print(f"Subsampling to: {sample_size}")
        
        # Random sample
        indices = random.sample(range(total_records), sample_size)
        
        normalized = []
        
        for idx, i in enumerate(indices):
            record = dataset["train"][i]
            
            # Build messages
            user_content = record["instruction"]
            if record.get("input") and record["input"].strip():
                user_content += f"\n\n{record['input']}"
            
            messages = [
                {"role": "user", "content": user_content},
                {"role": "assistant", "content": record["output"]}
            ]
            
            # Simple category inference based on instruction
            instruction_lower = record["instruction"].lower()
            if "?" in instruction_lower or "what" in instruction_lower or "how" in instruction_lower:
                category = "qa"
            elif "explain" in instruction_lower or "describe" in instruction_lower:
                category = "explain"
            elif "write" in instruction_lower or "create" in instruction_lower:
                category = "generation"
            else:
                category = "chat"
            
            normalized.append({
                "messages": messages,
                "lang": "bn",
                "category": category,
                "sample_id": f"bongchat_{idx}",
                "conversation_id": f"bongchat_{idx}",
                "provenance": {
                    "source": "lumatic-ai/BongChat-v1-253k",
                    "license": "MIT",
                    "original_record_id": str(i)
                }
            })
        
        # Save normalized data
        output_path = OUTPUT_DIR / "bongchat_10k.jsonl"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for r in normalized:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        
        print(f"✅ BongChat normalized successfully")
        print(f"   Records: {len(normalized)} -> {output_path}")
        
        # Category distribution
        cat_counts = Counter(r['category'] for r in normalized)
        print(f"   Category distribution:")
        for cat, count in cat_counts.items():
            print(f"     {cat}: {count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to normalize BongChat: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("="*80)
    print("NEXUSAI DATASET NORMALIZATION")
    print("="*80)
    print(f"Output directory: {OUTPUT_DIR}")
    
    results = {}
    
    # Normalize GSM8K
    results['gsm8k'] = normalize_gsm8k()
    
    # Normalize BongChat
    results['bongchat'] = normalize_bongchat()
    
    # Summary
    print("\n" + "="*80)
    print("NORMALIZATION SUMMARY")
    print("="*80)
    for name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{name}: {status}")

if __name__ == "__main__":
    main()
