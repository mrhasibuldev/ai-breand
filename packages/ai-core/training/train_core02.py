#!/usr/bin/env python3
"""
Core-02 Instruction Training Script
Uses SafeTrainingEngine for OOM/NaN protection and checkpoint resume
"""
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "models"))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import json
from training.safe_training_engine import SafeTrainingEngine, OOMError, NaNError
from training.core02_config import Core02TrainingConfig, CPU_CONFIG
from models.nexusai_core_02.config.model_config import NexusAICore02Config

class SentencePieceTokenizer:
    def __init__(self, tokenizer_path):
        from sentencepiece import SentencePieceProcessor
        self.sp = SentencePieceProcessor()
        self.sp.load(tokenizer_path)
    
    def get_vocab_size(self):
        return self.sp.get_piece_size()
    
    def pad_id(self):
        return self.sp.pad_id()
    
    def eos_id(self):
        return self.sp.eos_id()

class JSONLDataset(Dataset):
    def __init__(self, jsonl_path, tokenizer, max_len=512):
        self.tokenizer = tokenizer
        self.max_len = max_len
        self.records = []
        
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    self.records.append(json.loads(line))
    
    def __len__(self):
        return len(self.records)
    
    def __getitem__(self, idx):
        record = self.records[idx]
        user_content = ""
        assistant_content = ""
        for m in record['messages']:
            if m['role'] == 'user':
                user_content = m['content']
            elif m['role'] == 'assistant':
                assistant_content = m['content']
        
        user_ids = self.tokenizer.sp.encode(user_content)
        assistant_ids = self.tokenizer.sp.encode(assistant_content)
        
        bos = self.tokenizer.bos_id()
        eos = self.tokenizer.eos_id()
        pad = self.tokenizer.pad_id()
        
        seq = [bos] + user_ids + [eos] + assistant_ids + [eos]
        
        if len(seq) > self.max_len:
            seq = seq[:self.max_len]
        else:
            seq = seq + [pad] * (self.max_len - len(seq))
        
        input_ids = torch.tensor(seq[:-1], dtype=torch.long)
        labels = torch.tensor(seq[1:], dtype=torch.long)
        
        return {'input_ids': input_ids, 'labels': labels}

class SimpleModel(nn.Module):
    def __init__(self, vocab_size, d_model=256, n_layers=6, n_heads=8, max_len=512):
        super().__init__()
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.transformer = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(d_model, n_heads, batch_first=True),
            num_layers=n_layers
        )
        self.output = nn.Linear(d_model, vocab_size)
    
    def forward(self, input_ids, labels=None):
        x = self.embedding(input_ids)
        x = self.transformer(x)
        logits = self.output(x)
        
        if labels is not None:
            loss = nn.functional.cross_entropy(
                logits.view(-1, self.vocab_size),
                labels.view(-1),
                ignore_index=0
            )
            return loss
        return logits

def main():
    print("="*80)
    print("CORE-02 INSTRUCTION TRAINING")
    print("="*80)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Device: {device}")
    
    config = CPU_CONFIG if device == 'cpu' else Core02TrainingConfig()
    config.device = device
    
    config_dict = {
        'learning_rate': config.learning_rate,
        'weight_decay': config.weight_decay,
        'warmup_steps': config.warmup_steps,
        'max_grad_norm': config.max_grad_norm,
        'save_every': config.save_every,
        'validation_every': config.validation_every,
        'use_amp': config.use_amp
    }
    
    tokenizer_path = Path("tokenizer/bpe_8k/sp_bpe_8k.model")
    if not tokenizer_path.exists():
        tokenizer_path = Path("packages/ai-core/tokenizer/bpe_8k/sp_bpe_8k.model")
    
    tokenizer = SentencePieceTokenizer(str(tokenizer_path))
    print(f"Tokenizer loaded: vocab_size={tokenizer.get_vocab_size()}")
    
    model = SimpleModel(
        vocab_size=tokenizer.get_vocab_size(),
        d_model=256,
        n_layers=6,
        n_heads=8,
        max_len=config.sequence_length
    )
    print(f"Model initialized")
    
    engine = SafeTrainingEngine(model, tokenizer, config_dict, config.output_dir, device)
    engine.setup_optimizer()
    print(f"Safe training engine initialized")
    
    train_dataset = JSONLDataset(config.dataset_path, tokenizer, config.sequence_length)
    val_dataset = JSONLDataset(config.val_path, tokenizer, config.sequence_length)
    
    train_loader = DataLoader(train_dataset, batch_size=config.batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=config.batch_size, shuffle=False)
    
    print(f"Train dataset: {len(train_dataset)} records")
    print(f"Val dataset: {len(val_dataset)} records")
    
    print("\n" + "="*80)
    print("TRAINING STARTED")
    print("="*80)
    
    for epoch in range(config.epochs):
        print(f"\nEpoch {epoch + 1}/{config.epochs}")
        
        try:
            train_loss = engine.train_epoch(train_loader)
            print(f"Train Loss: {train_loss:.4f}")
            
            val_loss = engine.validate_epoch(val_loader)
            print(f"Val Loss: {val_loss:.4f}")
            
            if val_loss < engine.best_val_loss:
                engine.best_val_loss = val_loss
                engine.save_checkpoint(is_best=True)
                print(f"New best checkpoint saved")
            else:
                engine.save_checkpoint()
                print(f"Checkpoint saved (step {engine.global_step})")
            
            engine.current_epoch += 1
            
        except (OOMError, NaNError) as e:
            print(f"ERROR: {e}")
            print("Training stopped. Last checkpoint preserved.")
            break
        except Exception as e:
            print(f"ERROR: {e}")
            break
    
    engine.save_training_summary({
        'final_train_loss': train_loss,
        'final_val_loss': val_loss,
        'epochs_completed': engine.current_epoch
    })
    
    print("\n" + "="*80)
    print("TRAINING COMPLETED")
    print("="*80)

if __name__ == "__main__":
    main()
