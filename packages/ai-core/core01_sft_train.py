"""
NexusAI Core-01 True SFT Trainer

Loads Core-01 Run3 pretrained checkpoint, initializes fresh SFT optimizer,
trains on sft_80k dataset with response-only loss.

Usage (Colab GPU):
    python core01_sft_train.py --data-dir datasets/sft_80k \
        --out checkpoints_core01_sft_run2 --max-steps 5000 --device cuda
"""
import argparse, json, os, sys, time, random, hashlib
import torch
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader

# Paths
AI_CORE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AI_CORE)
sys.path.insert(0, os.path.join(AI_CORE, "models"))

from core01.transformer import NexusAICore01
from core01.sft_dataset import collate, batch_has_supervision
from nexusai_core_01.config.model_config import NexusAICore01Config
import sentencepiece as spm


def serialize_conversation_sp(tokenizer, messages, max_len=512):
    """Serialization using SentencePiece directly (no add_special_tokens)."""
    bos_id, eos_id, pad_id = 2, 3, 0
    seq, supervise = [], []
    def add(text, is_assistant):
        ids = tokenizer.encode(text)  # SentencePiece encode
        seq.extend(ids)
        supervise.extend([is_assistant] * len(ids))
    for m in messages:
        if m["role"] == "user":
            seq.append(bos_id); supervise.append(False)
            add("user: " + m["content"], False)
            seq.append(eos_id); supervise.append(False)
        elif m["role"] == "assistant":
            add("assistant: " + m["content"], True)
            seq.append(eos_id); supervise.append(True)
    # Build shifted labels
    input_ids, labels = [], []
    for i in range(len(seq) - 1):
        input_ids.append(seq[i])
        labels.append(seq[i + 1] if supervise[i + 1] else -100)
    if len(input_ids) > max_len:
        input_ids = input_ids[:max_len]
        labels = labels[:max_len]
    return input_ids, labels


def set_seed(seed):
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_run3_checkpoint(device='cpu'):
    """Load Run3 pretrained checkpoint."""
    ckpt_path = 'packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt'
    if not os.path.exists(ckpt_path):
        raise FileNotFoundError(f'Run3 checkpoint not found: {ckpt_path}')
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    config = ckpt.get('config', {})
    # Build model config
    model_config = NexusAICore01Config(
        vocab_size=config.get('vocab_size', 8000),
        d_model=config.get('d_model', 256),
        n_layers=config.get('n_layers', 6),
        n_heads=config.get('n_heads', 8),
        d_ff=config.get('d_ff', 1024),
        max_len=config.get('max_len', 512),
        pad_id=config.get('pad_id', 0),
        unk_id=config.get('unk_id', 1),
        bos_id=config.get('bos_id', 2),
        eos_id=config.get('eos_id', 3),
    )
    model = NexusAICore01(model_config)
    model.load_state_dict(ckpt['model_state_dict'])
    print(f'[SFT] Loaded Run3 checkpoint: step={ckpt.get("step")}, epoch={ckpt.get("epoch")}')
    return model, model_config, ckpt


class SFTDataset(Dataset):
    """Load sft_80k format (instruction/context/response → messages or direct messages)."""

    def __init__(self, jsonl_path, tokenizer, max_len=512):
        self.records = []
        with open(jsonl_path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    rec = json.loads(line)
                    # Handle both messages format and instruction/context/response format
                    if 'messages' in rec:
                        messages = rec['messages']
                    else:
                        messages = []
                        if rec.get('instruction'):
                            user_text = rec['instruction']
                            if rec.get('context'):
                                user_text += '\n' + rec['context']
                            messages.append({'role': 'user', 'content': user_text})
                        if rec.get('response'):
                            messages.append({'role': 'assistant', 'content': rec['response']})
                    if messages:  # only if valid conversation
                        self.records.append(messages)
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        messages = self.records[idx]
        ids, labels = serialize_conversation_sp(self.tokenizer, messages, self.max_len)
        return {"input_ids": torch.tensor(ids, dtype=torch.long),
                "labels": torch.tensor(labels, dtype=torch.long)}


def evaluate_loss(model, loader, device):
    model.eval()
    total, count = 0.0, 0
    with torch.no_grad():
        for batch in loader:
            if not batch_has_supervision(batch["labels"]):
                continue
            ids = batch["input_ids"].to(device)
            labels = batch["labels"].to(device)
            attn = batch["attention_mask"].to(device)
            logits = model(ids, attention_mask=attn)
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)), labels.view(-1),
                ignore_index=-100)
            n = (labels != -100).sum().item()
            total += loss.item() * n
            count += n
    model.train()
    return total / max(count, 1)


def save_sft_checkpoint(model, config, path, extra=None):
    """Save SFT checkpoint with provenance."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ckpt = {
        'model_state_dict': model.state_dict(),
        'config': config.to_dict(),
        'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'model_status': 'INSTRUCTION_TUNING_COMPLETED',
    }
    if extra:
        ckpt.update(extra)
    torch.save(ckpt, path)
    sha256 = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    print(f'[SFT] Saved checkpoint: {path} sha256={sha256[:16]}...')
    return {'path': path, 'sha256': sha256}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--accum-steps", type=int, default=4)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--max-steps", type=int, default=5000)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--resume", default="")
    ap.add_argument("--checkpoint-interval", type=int, default=500)
    ap.add_argument("--eval-interval", type=int, default=500)
    ap.add_argument("--warmup-steps", type=int, default=200)
    args = ap.parse_args()

    set_seed(args.seed)
    device = ("cuda" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
    print(f'[SFT] device={device} torch={torch.__version__}')

    # Load Run3 pretrained weights
    model, config, run3_ckpt = load_run3_checkpoint(device)
    model.to(device)

    # Load tokenizer
    tokenizer = spm.SentencePieceProcessor(model_file='packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model')
    print(f'[SFT] Tokenizer vocab={tokenizer.get_piece_size()}')

    # Load datasets
    train_ds = SFTDataset(os.path.join(args.data_dir, "train.jsonl"), tokenizer, args.max_len)
    val_ds = SFTDataset(os.path.join(args.data_dir, "validation.jsonl"), tokenizer, args.max_len)
    print(f'[SFT] train={len(train_ds)} val={len(val_ds)}')

    # Fresh SFT optimizer (no pretraining optimizer state)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(args.max_steps, 1))

    # Resume SFT training if specified
    start_step = 0
    if args.resume and os.path.exists(args.resume):
        ckpt = torch.load(args.resume, map_location=device, weights_only=False)
        model.load_state_dict(ckpt['model_state_dict'])
        if "optimizer_state_dict" in ckpt:
            opt.load_state_dict(ckpt["optimizer_state_dict"])
        if "scheduler_state_dict" in ckpt:
            scheduler.load_state_dict(ckpt["scheduler_state_dict"])
        start_step = ckpt.get("global_step", 0)
        print(f'[SFT] Resumed from {args.resume} step={start_step}')

    # DataLoader
    PAD_ID = 0
    train_ld = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True,
                          collate_fn=lambda b: collate(b, PAD_ID),
                          drop_last=False)
    val_ld = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False,
                        collate_fn=lambda b: collate(b, PAD_ID))

    # Gradient scaler for FP16
    scaler = torch.cuda.amp.GradScaler() if device == 'cuda' else None

    model.train()
    step = start_step
    accumulated = 0
    t0 = time.time()
    history = []

    print(f'[SFT] Starting training: max_steps={args.max_steps} lr={args.lr} batch={args.batch_size} accum={args.accum_steps}')

    for epoch in range(100):  # loop epochs until max_steps
        for batch in train_ld:
            if not batch_has_supervision(batch["labels"]):
                continue

            ids = batch["input_ids"].to(device)
            labels = batch["labels"].to(device)
            attn = batch["attention_mask"].to(device)

            if scaler:
                with torch.cuda.amp.autocast():
                    logits = model(ids, attention_mask=attn)
                    loss = F.cross_entropy(
                        logits.view(-1, logits.size(-1)), labels.view(-1),
                        ignore_index=-100)
                scaler.scale(loss).backward()
            else:
                logits = model(ids, attention_mask=attn)
                loss = F.cross_entropy(
                    logits.view(-1, logits.size(-1)), labels.view(-1),
                    ignore_index=-100)
                loss.backward()

            accumulated += 1
            if accumulated >= args.accum_steps:
                if scaler:
                    scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                if scaler:
                    scaler.step(opt)
                    scaler.update()
                else:
                    opt.step()
                opt.zero_grad(set_to_none=True)
                scheduler.step()
                accumulated = 0
                step += 1

                if step % 20 == 0:
                    print(f'[SFT] step={step} loss={loss.item():.4f} lr={scheduler.get_last_lr()[0]:.6f} elapsed={time.time()-t0:.0f}s', flush=True)

                if step % args.checkpoint_interval == 0:
                    save_sft_checkpoint(model, config, f'{args.out}_step{step}.pt',
                                       extra={'global_step': step, 'optimizer_state_dict': opt.state_dict(),
                                              'scheduler_state_dict': scheduler.state_dict(), 'train_loss': loss.item()})

                if step % args.eval_interval == 0:
                    val_loss = evaluate_loss(model, val_ld, device)
                    history.append({'step': step, 'val_loss': val_loss})
                    print(f'[SFT] step={step} val_loss={val_loss:.4f}', flush=True)

                if step >= args.max_steps:
                    break

        if step >= args.max_steps:
            break

    # Final checkpoint
    val_loss = evaluate_loss(model, val_ld, device)
    meta = save_sft_checkpoint(model, config, f'{args.out}_final.pt',
                               extra={'global_step': step, 'train_loss': loss.item(),
                                      'val_loss': val_loss, 'history': history,
                                      'optimizer_state_dict': opt.state_dict(),
                                      'scheduler_state_dict': scheduler.state_dict()})
    print(f'[SFT] Training complete: steps={step} val_loss={val_loss:.4f}')


if __name__ == "__main__":
    main()
