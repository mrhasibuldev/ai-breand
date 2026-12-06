#!/usr/bin/env python3
"""
Dataset Acquisition Script
Download and validate external datasets for NexusAI
"""
import json
import os
import sys
import io
import hashlib
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "external"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def compute_sha256(file_path):
    """Compute SHA-256 checksum of a file"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256.update(chunk)
    return sha256.hexdigest()

def download_gsm8k():
    """Download GSM8K dataset"""
    print("="*80)
    print("DOWNLOADING GSM8K")
    print("="*80)
    
    try:
        from datasets import load_dataset
        
        # Download GSM8K (main config)
        print("Loading GSM8K from Hugging Face...")
        dataset = load_dataset("openai/gsm8k", "main")
        
        # Save to disk
        output_dir = DATA_DIR / "gsm8k"
        output_dir.mkdir(exist_ok=True)
        
        print(f"Saving to {output_dir}...")
        dataset.save_to_disk(str(output_dir))
        
        # Compute checksums
        checksums = {}
        for split in dataset.keys():
            split_file = output_dir / split / "dataset_info.json"
            if split_file.exists():
                checksums[split] = compute_sha256(split_file)
        
        # Save manifest
        manifest = {
            "dataset": "GSM8K",
            "source": "openai/gsm8k",
            "license": "MIT",
            "download_date": "2026-11-30",
            "splits": {
                "train": len(dataset["train"]),
                "test": len(dataset["test"])
            },
            "checksums": checksums
        }
        
        manifest_file = output_dir / "manifest.json"
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"✅ GSM8K downloaded successfully")
        print(f"   Train: {len(dataset['train'])} records")
        print(f"   Test: {len(dataset['test'])} records")
        print(f"   Manifest: {manifest_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to download GSM8K: {e}")
        return False

def download_bongchat():
    """Download BongChat dataset"""
    print("\n" + "="*80)
    print("DOWNLOADING BONGCHAT")
    print("="*80)
    
    try:
        from datasets import load_dataset
        
        # Download BongChat
        print("Loading BongChat from Hugging Face...")
        dataset = load_dataset("lumatic-ai/BongChat-v1-253k")
        
        # Save to disk
        output_dir = DATA_DIR / "bongchat"
        output_dir.mkdir(exist_ok=True)
        
        print(f"Saving to {output_dir}...")
        dataset.save_to_disk(str(output_dir))
        
        # Compute checksums
        checksums = {}
        for split in dataset.keys():
            split_file = output_dir / split / "dataset_info.json"
            if split_file.exists():
                checksums[split] = compute_sha256(split_file)
        
        # Save manifest
        manifest = {
            "dataset": "BongChat-v1-253k",
            "source": "lumatic-ai/BongChat-v1-253k",
            "license": "MIT",
            "download_date": "2026-11-30",
            "splits": {
                "train": len(dataset["train"])
            },
            "checksums": checksums
        }
        
        manifest_file = output_dir / "manifest.json"
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"✅ BongChat downloaded successfully")
        print(f"   Train: {len(dataset['train'])} records")
        print(f"   Manifest: {manifest_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to download BongChat: {e}")
        return False

def download_sangraha_bengali_sample():
    """Download Sangraha Bengali sample (not full corpus) - SKIPPED for now due to size"""
    print("\n" + "="*80)
    print("DOWNLOADING SANGRAHA BENGALI SAMPLE")
    print("="*80)
    
    print("⚠️ SKIPPED: Sangraha is very large (>10GB)")
    print("   Will be downloaded separately after resource assessment")
    print("   Focus on GSM8K and BongChat first")
    
    return False

def main():
    print("="*80)
    print("NEXUSAI DATASET ACQUISITION")
    print("="*80)
    print(f"Data directory: {DATA_DIR}")
    
    results = {}
    
    # Priority 1: GSM8K (smallest, critical for Core-03)
    results['gsm8k'] = download_gsm8k()
    
    # Priority 2: BongChat (medium size, critical for Core-02/04)
    results['bongchat'] = download_bongchat()
    
    # Priority 3: Sangraha Bengali sample (large, for Core-01)
    results['sangraha'] = download_sangraha_bengali_sample()
    
    # Summary
    print("\n" + "="*80)
    print("ACQUISITION SUMMARY")
    print("="*80)
    for name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{name}: {status}")
    
    # Save overall manifest
    overall_manifest = {
        "acquisition_date": "2026-11-30",
        "datasets": results,
        "excluded": ["dolly-databricks-15k (CC-BY-SA-3.0 - share-alike)"]
    }
    
    manifest_file = DATA_DIR / "acquisition_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(overall_manifest, f, indent=2)
    
    print(f"\nOverall manifest: {manifest_file}")

if __name__ == "__main__":
    main()
