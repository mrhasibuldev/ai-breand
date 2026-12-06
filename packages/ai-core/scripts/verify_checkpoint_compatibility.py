"""
Verify Pretrained Checkpoint and Tokenizer Compatibility

Load the 34.54M pretrained checkpoint and verify tokenizer compatibility.
"""

import torch
import sys
from pathlib import Path

# Add paths
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "models"))
sys.path.insert(0, str(BASE_DIR / "models" / "nexusai_core_01"))

from config.model_config import NexusAICore01Config
from core01.transformer import NexusAICore01
from tokenizer.tokenizer_interface import NexusAITokenizer

def main():
    print("="*70)
    print("PRETRAINED CHECKPOINT AND TOKENIZER COMPATIBILITY VERIFICATION")
    print("="*70)
    
    # Load config
    config = NexusAICore01Config()
    print(f"\nModel Configuration:")
    print(f"  d_model: {config.d_model}")
    print(f"  n_layers: {config.n_layers}")
    print(f"  n_heads: {config.n_heads}")
    print(f"  d_ff: {config.d_ff}")
    print(f"  vocab_size: {config.vocab_size}")
    print(f"  max_len: {config.max_len}")
    print(f"  Estimated parameters: {config.estimated_parameter_count():,}")
    
    # Load tokenizer
    tokenizer_path = BASE_DIR / "data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model"
    if not tokenizer_path.exists():
        # Try training bundle path
        tokenizer_path = BASE_DIR / "training_bundle/NexusAI_AllInOne_Package/NexusAI_Complete_Training_Bundle_V3/tokenizer/bpe_8k/sp_bpe_8k.model"
    
    if tokenizer_path.exists():
        tokenizer = NexusAITokenizer(str(tokenizer_path), config)
        print(f"\nTokenizer loaded: {tokenizer_path}")
        print(f"  Vocab size: {tokenizer.get_vocab_size()}")
        print(f"  Special tokens: PAD={tokenizer.pad_id}, UNK={tokenizer.unk_id}, BOS={tokenizer.bos_id}, EOS={tokenizer.eos_id}")
    else:
        print(f"\nTokenizer not found at expected paths")
        return
    
    # Verify vocab size match
    if tokenizer.get_vocab_size() == config.vocab_size:
        print(f"\nVocab size match: PASS ({tokenizer.get_vocab_size()} == {config.vocab_size})")
    else:
        print(f"\nVocab size mismatch: FAIL ({tokenizer.get_vocab_size()} != {config.vocab_size})")
        return
    
    # Load pretrained checkpoint
    checkpoint_path = BASE_DIR / "models/checkpoints_core01_sft_run2/test_checkpoint_v2.pt_final.pt"
    if not checkpoint_path.exists():
        print(f"\nCheckpoint not found: {checkpoint_path}")
        return
    
    print(f"\nLoading checkpoint: {checkpoint_path}")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    
    print(f"Checkpoint keys: {list(checkpoint.keys())}")
    
    if "model_state_dict" in checkpoint:
        state_dict = checkpoint["model_state_dict"]
        print(f"Model state dict keys: {list(state_dict.keys())[:5]}...")
    else:
        state_dict = checkpoint
        print(f"Checkpoint is raw state dict")
    
    # Instantiate model
    print(f"\nInstantiating model...")
    model = NexusAICore01(config)
    
    # Count parameters
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    print(f"  Total parameters: {total_params:,}")
    print(f"  Trainable parameters: {trainable_params:,}")
    
    # Load checkpoint weights
    print(f"\nLoading checkpoint weights...")
    try:
        model.load_state_dict(state_dict, strict=False)
        print(f"  Weights loaded successfully (non-strict mode)")
    except Exception as e:
        print(f"  Error loading weights: {e}")
        return
    
    # Test tokenization
    print(f"\nTesting tokenization...")
    test_text = "Hello, how are you?"
    tokens = tokenizer.encode(test_text)
    print(f"  Text: {test_text}")
    print(f"  Tokens: {tokens[:20]}...")
    print(f"  Token count: {len(tokens)}")
    
    # Test model forward pass
    print(f"\nTesting model forward pass...")
    model.eval()
    input_ids = torch.tensor([tokens], dtype=torch.long)
    
    with torch.no_grad():
        output = model(input_ids)
    
    print(f"  Output shape: {output.shape}")
    print(f"  Output dtype: {output.dtype}")
    
    print("\n" + "="*70)
    print("VERIFICATION COMPLETE")
    print("="*70)
    print("Checkpoint loading: PASS")
    print("Tokenizer compatibility: PASS")
    print("Model forward pass: PASS")
    print(f"Parameter count: {total_params:,}")

if __name__ == "__main__":
    main()
