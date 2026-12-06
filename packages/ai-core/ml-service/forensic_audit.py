#!/usr/bin/env python3
"""
NexusAI Forensic Model Audit
Comprehensive checkpoint inspection and compatibility verification
"""
import os
import sys
import json
import hashlib
import torch
import time
import io
from pathlib import Path

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add paths
AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_ROOT = os.path.join(AI_CORE, "models")
TOKENIZER_8K = os.path.join(AI_CORE, "data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model")

for p in (AI_CORE, os.path.join(AI_CORE, "models")):
    if p not in sys.path:
        sys.path.insert(0, p)

def sha256_file(path, chunk=1<<20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(chunk), b''):
            h.update(c)
    return h.hexdigest()

def load_checkpoint_info(path):
    """Load checkpoint and inspect state dict"""
    try:
        ckpt = torch.load(path, map_location='cpu', weights_only=False)
        info = {
            "keys": list(ckpt.keys()) if isinstance(ckpt, dict) else ["<not a dict>"],
            "state_dict_keys": [],
            "model_state_dict_keys": [],
            "config": None,
            "step": None,
            "epoch": None,
            "optimizer_state": None
        }
        
        if isinstance(ckpt, dict):
            if "model_state_dict" in ckpt:
                info["model_state_dict_keys"] = list(ckpt["model_state_dict"].keys())
                # Sample a few tensor shapes
                for k in list(ckpt["model_state_dict"].keys())[:5]:
                    tensor = ckpt["model_state_dict"][k]
                    info[f"shape_{k}"] = list(tensor.shape) if hasattr(tensor, 'shape') else str(type(tensor))
            if "config" in ckpt:
                info["config"] = str(ckpt["config"])
            if "step" in ckpt:
                info["step"] = ckpt["step"]
            if "epoch" in ckpt:
                info["epoch"] = ckpt["epoch"]
            if "optimizer_state_dict" in ckpt:
                info["optimizer_state"] = "present"
            else:
                info["optimizer_state"] = "absent"
        
        return info, None
    except Exception as e:
        return None, str(e)

def count_parameters(state_dict):
    """Count total parameters in state dict"""
    total = 0
    shapes = {}
    for k, v in state_dict.items():
        if hasattr(v, 'shape'):
            shape = list(v.shape)
            params = 1
            for dim in shape:
                params *= dim
            total += params
            shapes[k] = shape
    return total, shapes

def inspect_tokenizer(path):
    """Inspect SentencePiece tokenizer"""
    try:
        import sentencepiece as spm
        sp = spm.SentencePieceProcessor(model_file=path)
        return {
            "vocab_size": sp.get_piece_size(),
            "bos_id": sp.bos_id(),
            "eos_id": sp.eos_id(),
            "pad_id": sp.pad_id(),
            "unk_id": sp.unk_id(),
            "exists": True
        }
    except Exception as e:
        return {"exists": False, "error": str(e)}

def main():
    print("=" * 80)
    print("NEXUSAI FORENSIC MODEL AUDIT")
    print("=" * 80)
    
    # Model definitions from registry
    models = {
        "nexus-core-01-34m": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_core01_34m/checkpoint_maxsteps_34M.pt"),
            "expected_params": 34543424,
            "expected_sha256": "80fd3655165246fbd86d333845dce97f9f7722d1300976143f91ef66353178da"
        },
        "nexus-core-01": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_core01_run3/checkpoint_final.pt"),
            "expected_params": 8842560,
            "expected_sha256": "ad515cadea433d1782e9f1d5f8806d850ee519b86b42b4b9db11c3b3f4bb7830"
        },
        "nexus-core-02": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_core02_sft_v2/checkpoint_final.pt"),
            "expected_params": 20347712,
            "expected_sha256": "906d6024511f3e8ab48f36d077be391e2eae47573fa4ba29ba8e550c690cbb18"
        },
        "nexus-core-03": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_core03_sft_v2/checkpoint_final.pt"),
            "expected_params": 8842560,
            "expected_sha256": "1ff83fb9ecd93944969c4086c206e2647c844c182c420b857e2f12b558d5e956"
        },
        "nexus-core-04": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_core04_sft_v3/checkpoint_final.pt"),
            "expected_params": 33419072,
            "expected_sha256": "e46383195d328b9105950939f66b0c36c6363f5b6bc5247c210efa99b5d17c48"
        },
        "nexus-medium": {
            "checkpoint": os.path.join(MODELS_ROOT, "checkpoints_medium/final_model.pt"),
            "expected_params": 2452544,
            "expected_sha256": "4f592af9846b89652eb7"  # prefix only
        }
    }
    
    # Inspect tokenizer
    print("\n" + "=" * 80)
    print("TOKENIZER AUDIT")
    print("=" * 80)
    tok_info = inspect_tokenizer(TOKENIZER_8K)
    print(json.dumps(tok_info, indent=2))
    
    # Test tokenization
    if tok_info["exists"]:
        import sentencepiece as spm
        sp = spm.SentencePieceProcessor(model_file=TOKENIZER_8K)
        test_texts = [
            "Hello",
            "What is the capital of Bangladesh?",
            "Explain how a neural network works.",
            "তুমি কেমন আছ?",
            "বাংলাদেশের রাজধানী কী?",
            "Neural network kivabe kaj kore?",
            "Tumi ki Bangla bujhte paro?"
        ]
        print("\nTokenization Test:")
        for text in test_texts:
            ids = sp.encode(text, out_type=int)
            decoded = sp.decode(ids)
            print(f"  '{text}' -> {len(ids)} tokens -> '{decoded}'")
    
    # Inspect each model
    print("\n" + "=" * 80)
    print("CHECKPOINT AUDIT")
    print("=" * 80)
    
    for model_id, spec in models.items():
        print(f"\n--- {model_id} ---")
        ckpt_path = spec["checkpoint"]
        
        # File info
        if os.path.exists(ckpt_path):
            size_mb = os.path.getsize(ckpt_path) / (1024 * 1024)
            print(f"File size: {size_mb:.2f} MB")
            
            # SHA256
            actual_sha256 = sha256_file(ckpt_path)
            expected_sha256 = spec["expected_sha256"]
            sha_match = actual_sha256 == expected_sha256 or actual_sha256.startswith(expected_sha256)
            print(f"SHA256: {actual_sha256[:16]}... (expected: {expected_sha256[:16]}...) - {'MATCH' if sha_match else 'MISMATCH'}")
            
            # Load checkpoint
            ckpt_info, error = load_checkpoint_info(ckpt_path)
            if error:
                print(f"ERROR loading checkpoint: {error}")
            else:
                print(f"Checkpoint keys: {ckpt_info['keys'][:5]}...")
                
                if ckpt_info["model_state_dict_keys"]:
                    # Try to count parameters
                    try:
                        full_ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=False)
                        if "model_state_dict" in full_ckpt:
                            params, shapes = count_parameters(full_ckpt["model_state_dict"])
                            print(f"Actual parameters: {params:,}")
                            print(f"Expected parameters: {spec['expected_params']:,}")
                            print(f"Match: {params == spec['expected_params']}")
                            print(f"Sample shapes: {list(shapes.items())[:3]}")
                    except Exception as e:
                        print(f"Error counting parameters: {e}")
                
                if ckpt_info["step"]:
                    print(f"Training step: {ckpt_info['step']}")
                if ckpt_info["epoch"]:
                    print(f"Training epoch: {ckpt_info['epoch']}")
                if ckpt_info["config"]:
                    print(f"Config present: {ckpt_info['config'][:200]}...")
        else:
            print(f"FILE NOT FOUND: {ckpt_path}")

if __name__ == "__main__":
    main()
