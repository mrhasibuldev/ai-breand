#!/usr/bin/env python3
"""
Minimal test without SafeTrainingEngine to isolate the issue
"""
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

class SyntheticDataset(Dataset):
    def __init__(self, num_samples=10, seq_len=32):
        self.num_samples = num_samples
        self.seq_len = seq_len
    
    def __len__(self):
        return self.num_samples
    
    def __getitem__(self, idx):
        input_ids = torch.randint(0, 100, (self.seq_len,))
        labels = torch.randint(0, 100, (self.seq_len,))
        return {'input_ids': input_ids, 'labels': labels}

class SimpleModel(nn.Module):
    def __init__(self, vocab_size=100):
        super().__init__()
        self.vocab_size = vocab_size
        self.embedding = nn.Embedding(vocab_size, 64)
        self.transformer = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(64, 4, batch_first=True),
            num_layers=2
        )
        self.output = nn.Linear(64, vocab_size)
    
    def forward(self, input_ids, labels=None):
        x = self.embedding(input_ids)
        x = self.transformer(x)
        logits = self.output(x)
        
        if labels is not None:
            loss = nn.functional.cross_entropy(
                logits.view(-1, self.vocab_size),
                labels.view(-1)
            )
            return loss
        return logits

def main():
    print("Minimal test without SafeTrainingEngine...")
    
    model = SimpleModel()
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-5)
    
    dataset = SyntheticDataset(num_samples=10)
    loader = DataLoader(dataset, batch_size=2)
    
    global_step = 0
    for step in range(5):
        batch = next(iter(loader))
        input_ids = batch['input_ids']
        labels = batch['labels']
        
        optimizer.zero_grad()
        loss = model(input_ids, labels)
        loss.backward()
        optimizer.step()
        
        print(f"Step {global_step}: Loss = {loss.item():.4f}")
        global_step += 1
    
    print("Test passed!")

if __name__ == "__main__":
    main()
