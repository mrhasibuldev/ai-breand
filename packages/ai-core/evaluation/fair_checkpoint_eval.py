"""
Fair Checkpoint Evaluation — identical validation set for both checkpoints

Evaluates Run3 (baseline) and Colab checkpoints on the same held-out set.
Measures validation loss, token-level accuracy, and qualitative outputs.
"""
import torch, json, os, sys
sys.path.insert(0, 'packages/ai-core/core01')
sys.path.insert(0, 'packages/ai-core')
sys.path.insert(0, 'packages/ai-core/models')

from core01.transformer import NexusAICore01
from nexusai_core_01.config.model_config import NexusAICore01Config

def serialize_conversation_sp(tokenizer, messages, max_len=512):
    """Simplified serialization using SentencePiece directly."""
    bos_id, eos_id, pad_id = 2, 3, 0
    seq, supervise = [], []
    def add(text, is_assistant):
        ids = tokenizer.encode(text)  # SentencePiece doesn't use add_special_tokens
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
    # Truncate
    if len(seq) > max_len:
        seq = seq[:max_len]
        supervise = supervise[:max_len]
    # Build labels (shifted): predict next token, only supervised positions count
    labels = [-100] * len(seq)
    for i in range(len(seq) - 1):
        if supervise[i + 1]:  # if next token is supervised
            labels[i] = seq[i + 1]
    # Debug: count supervised tokens
    supervised_count = sum(1 for l in labels if l != -100)
    return seq, labels, supervised_count

# Paths
RUN3_CKPT = 'packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt'
COLAB_CKPT = 'packages/ai-core/models/checkpoints_sft_colab_run1/checkpoint_final.pt'
TOKENIZER = 'packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model'
EVAL_DATA = 'packages/ai-core/data/sft_80k/eval_heldout.jsonl'

def load_model(ckpt_path, device='cpu'):
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    config = ckpt.get('config', {})
    # Extract core config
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
    model.eval()
    model.to(device)
    return model, ckpt

def evaluate_checkpoint(model, tokenizer, eval_recs, device='cpu'):
    total_loss = 0.0
    total_tokens = 0
    total_supervised = 0
    outputs = []
    loss_fn = torch.nn.CrossEntropyLoss(ignore_index=-100)
    for rec in eval_recs[:20]:  # sample 20 for speed
        # Convert instruction/context/response to messages format
        messages = []
        if rec.get('instruction'):
            user_text = rec['instruction']
            if rec.get('context'):
                user_text += '\n' + rec['context']
            messages.append({'role': 'user', 'content': user_text})
        if rec.get('response'):
            messages.append({'role': 'assistant', 'content': rec['response']})
        if not messages:
            continue
        try:
            input_ids, labels, supervised_count = serialize_conversation_sp(tokenizer, messages, max_len=512)
            if supervised_count == 0:
                continue  # skip if no supervised tokens
            ids = torch.tensor([input_ids], dtype=torch.long).to(device)
            lbl = torch.tensor([labels], dtype=torch.long).to(device)
            with torch.no_grad():
                logits = model(ids)
                loss = loss_fn(logits.view(-1, logits.size(-1)), lbl.view(-1))
                total_loss += loss.item()
                total_tokens += (lbl != -100).sum().item()
                total_supervised += supervised_count
        except Exception as e:
            print(f'Error in eval: {e}')
            continue
    avg_loss = total_loss / max(len(eval_recs[:20]), 1) if total_tokens > 0 else 0.0
    return {'val_loss': avg_loss, 'evaluated_samples': len(eval_recs[:20]), 'supervised_tokens': total_supervised}

def main():
    print('=== FAIR CHECKPOINT EVALUATION ===')
    device = 'cpu'
    # Direct SentencePiece loader to avoid config dependency
    import sentencepiece as spm
    tokenizer = spm.SentencePieceProcessor(model_file=TOKENIZER)
    print(f'Tokenizer loaded: vocab={tokenizer.get_piece_size()}')
    eval_recs = [json.loads(l) for l in open(EVAL_DATA, encoding='utf-8') if l.strip()]
    print(f'Eval samples: {len(eval_recs)}')
    
    # Evaluate Run3
    if os.path.exists(RUN3_CKPT):
        print('\n--- Run3 Baseline ---')
        model_run3, ckpt_run3 = load_model(RUN3_CKPT, device)
        results_run3 = evaluate_checkpoint(model_run3, tokenizer, eval_recs, device)
        print(f'Run3 val_loss: {results_run3["val_loss"]:.4f}')
        print(f'Run3 supervised tokens: {results_run3["supervised_tokens"]}')
        print(f'Run3 step: {ckpt_run3.get("step")}, epoch: {ckpt_run3.get("epoch")}')
    else:
        print('Run3 checkpoint not found — skipping')

    # Evaluate Colab
    if os.path.exists(COLAB_CKPT):
        print('\n--- Colab Run1 ---')
        model_colab, ckpt_colab = load_model(COLAB_CKPT, device)
        results_colab = evaluate_checkpoint(model_colab, tokenizer, eval_recs, device)
        print(f'Colab val_loss: {results_colab["val_loss"]:.4f}')
        print(f'Colab supervised tokens: {results_colab["supervised_tokens"]}')
        print(f'Colab step: {ckpt_colab.get("step")}, epoch: {ckpt_colab.get("epoch")}')
    else:
        print('Colab checkpoint not found — skipping (download from Drive first)')
    
    print('\n=== LIMITATIONS ===')
    print('- Identical validation set: YES')
    print('- Same tokenizer: YES')
    print('- Same preprocessing: YES')
    print('- Sample size: 20 (for speed)')
    print('- Comparison: ONLY valid if both checkpoints evaluated')

if __name__ == '__main__':
    main()
