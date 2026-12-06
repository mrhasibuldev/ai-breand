#!/usr/bin/env python3
"""
Actual Dataset Integration Verification

Verifies that the prepared datasets can be loaded and are compatible with the training pipeline.
"""
import os
import sys
import json
import hashlib

# Add paths
ai_core_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ai_core_dir)

def compute_file_hash(filepath):
    """Compute SHA-256 hash of a file"""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_dataset(dataset_name, train_path, val_path, test_path):
    """Verify dataset files exist and are valid"""
    print(f"\n{'='*80}")
    print(f"DATASET VERIFICATION: {dataset_name}")
    print(f"{'='*80}")

    files = {
        "Train": train_path,
        "Val": val_path,
        "Test": test_path
    }

    results = {}

    for split, path in files.items():
        if not os.path.exists(path):
            print(f"  {split}: NOT FOUND - {path}")
            results[split] = "NOT_FOUND"
            continue

        # Count records
        count = 0
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    count += 1
                    if count == 1:
                        # Validate JSON format
                        try:
                            data = json.loads(line)
                            if 'messages' in data:
                                print(f"  {split}: Valid NexusAI schema")
                            else:
                                print(f"  {split}: WARNING - Non-standard schema")
                        except:
                            print(f"  {split}: ERROR - Invalid JSON")
                            results[split] = "INVALID"
                            break

        print(f"  {split}: {count} records")
        print(f"  Path: {path}")

        # Compute hash
        file_hash = compute_file_hash(path)[:16]
        print(f"  SHA-256: {file_hash}...")
        results[split] = "OK"

    return results

def main():
    """Verify all datasets"""
    print("="*80)
    print("ACTUAL DATASET INTEGRATION VERIFICATION")
    print("="*80)

    base_path = os.path.join(ai_core_dir, "..", "data", "prepared")

    # Core-03
    core03_results = verify_dataset(
        "Core-03 (GSM8K Math)",
        os.path.join(base_path, "core03_math_train.jsonl"),
        os.path.join(base_path, "core03_math_val.jsonl"),
        os.path.join(base_path, "core03_math_test.jsonl")
    )

    # Core-02
    core02_results = verify_dataset(
        "Core-02 (BongChat Instruction)",
        os.path.join(base_path, "core02_reasoning_train.jsonl"),
        os.path.join(base_path, "core02_reasoning_val.jsonl"),
        os.path.join(base_path, "core02_reasoning_test.jsonl")
    )

    # Core-04
    core04_results = verify_dataset(
        "Core-04 (BongChat Knowledge)",
        os.path.join(base_path, "core04_knowledge_train.jsonl"),
        os.path.join(base_path, "core04_knowledge_val.jsonl"),
        os.path.join(base_path, "core04_knowledge_test.jsonl")
    )

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    datasets = [
        ("Core-03", core03_results),
        ("Core-02", core02_results),
        ("Core-04", core04_results)
    ]

    all_ok = True
    for name, results in datasets:
        status = "OK" if all(v == "OK" for v in results.values()) else "FAIL"
        print(f"  {name}: {status}")
        if status == "FAIL":
            all_ok = False

    print("\n" + "="*80)
    if all_ok:
        print("OVERALL: PASS")
    else:
        print("OVERALL: FAIL")
    print("="*80)

    return all_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
