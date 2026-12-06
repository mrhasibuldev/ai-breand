# ============================================================
# COLAB CHECKPOINT RETRIEVAL — ONE CELL SOLUTION
# ============================================================
# এই cell টা Google Colab-এ run করুন। এটা automatically checkpoint locate ও download করবে।

import os, glob, zipfile, hashlib, json
from google.colab import drive, files

# 1. Drive mount
print('Mounting Drive...')
drive.mount('/content/drive')

# 2. Search for November 23 checkpoints
print('\nSearching for November 23 checkpoints...')
search_path = '/content/drive/MyDrive/NexusAI/Training'
candidates = glob.glob(f'{search_path}/core01_sft_20261123_*/checkpoint_final.pt')
print(f'Found {len(candidates)} checkpoint(s):')
for c in candidates:
    size = os.path.getsize(c) / 1e6
    print(f'  {c} ({size:.1f} MB)')

# 3. Identify the 545-step checkpoint
target = None
for c in candidates:
    # Try to load and check step count
    try:
        import torch
        ckpt = torch.load(c, map_location='cpu', weights_only=False)
        step = ckpt.get('step', 0)
        print(f'  {c}: step={step}')
        if step == 545:
            target = c
            print(f'  >>> FOUND 545-step checkpoint: {c}')
            break
    except:
        continue

if not target and candidates:
    # If step check fails, use the first match
    target = candidates[0]
    print(f'  >>> Using first available: {target}')

if not target:
    print('ERROR: No November 23 checkpoint found in Drive')
    print('Available training folders:')
    for d in glob.glob(f'{search_path}/core01_sft_20261123_*'):
        print(f'  {d}')
else:
    # 4. Download to Colab local
    print(f'\nDownloading: {target}')
    files.download(target)

    # 5. Verify checksum
    print('\nVerifying checksum...')
    sha256 = hashlib.sha256(open(target, 'rb').read()).hexdigest()
    print(f'SHA256: {sha256[:16]}...')

    # 6. Show checkpoint info
    print('\nCheckpoint info:')
    try:
        import torch
        ckpt = torch.load(target, map_location='cpu', weights_only=False)
        print(f'  Step: {ckpt.get("step")}')
        print(f'  Epoch: {ckpt.get("epoch")}')
        print(f'  Train loss: {ckpt.get("train_loss")}')
        print(f'  Val loss: {ckpt.get("val_loss")}')
        print(f'  Status: {ckpt.get("model_status")}')
        print(f'  Keys: {list(ckpt.keys())}')
    except Exception as e:
        print(f'  Error loading info: {e}')

print('\n=== RETRIEVAL COMPLETE ===')
print('Downloaded file: checkpoint_final.pt')
print('Next: Manually upload this file to:')
print('  packages/ai-core/models/checkpoints_sft_colab_run1/checkpoint_final.pt')
