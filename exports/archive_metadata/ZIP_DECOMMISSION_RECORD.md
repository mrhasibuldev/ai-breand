# ZIP 6 / ZIP 7 Decommission Record

Date: 2026-12-08
Status: Retired after content verification

## Archives

| Archive | Size (bytes) | SHA-256 |
|---|---:|---|
| `exports/NEXUSAI_CORE01_RUN4_SINGLE_UPLOAD_BUNDLE.zip` | 173,914,048 | `8b2129649c840e1b7009ea57babacd0e3831185852a070cd4391fbcdda3849ef` |
| `exports/NEXUSAI_UNIVERSAL_TRAINING_PACKAGE.zip` | 173,913,680 | `f20d38eee9148367068624f51b56575bac6bd719114c14d8d9bc52fffe86e644` |

Combined size: 347,827,728 bytes (331.72 MiB).

## Verification evidence

All members were listed and hashed. The full member audit is preserved in
`ZIP6_ZIP7_MEMBER_AUDIT.json`.

| Item | SHA-256 | Independently preserved copy |
|---|---|---|
| ZIP 6 `checkpoint/checkpoint_final.pt` (106,777,501 B) | `ad515cadea433d1782e9f1d5f8806d850ee519b86b42b4b9db11c3b3f4bb7830` | `packages/ai-core/models/checkpoints_core01_run3/checkpoint_final.pt` (Git LFS) |
| ZIP 7 `checkpoints/verified/core01_run3_checkpoint_final.pt` | `ad515cadea433d1782e9f1d5f8806d850ee519b86b42b4b9db11c3b3f4bb7830` | Same LFS checkpoint |
| ZIP 6 `dataset/corpus_train.jsonl` (385,217,021 B) | `5f8572edd816ac875a7f52915bc6326635d7a483e0ca3f33b70fffdda7e28376` | `packages/ai-core/data/phase2/run4_corpus/corpus_train.jsonl` |
| ZIP 7 `datasets/verified_data/corpus_train.jsonl` | `5f8572edd816ac875a7f52915bc6326635d7a483e0ca3f33b70fffdda7e28376` | Same local corpus |
| ZIP 7 `tokenizer/sp_bpe_8k.model` | `2fcc6a87c9ded27d1f8ad6c2dc0ff747ca4dc52db68ffde9a6e229b2cd3d8052` | `packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model` |
| ZIP 7 `tokenizer/sp_bpe_8k.vocab` | `8e499079703b5f749769e529d6a2a2835cea58b5f56c72332ab6f1e765c65c15` | `packages/ai-core/data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.vocab` |
| ZIP 6 nested `training/NEXUSAI_CORE01_RUN4_BUNDLE.zip` | `778ded61720651951e1dc24ce02e3c36aa520c187498e9657d826af3a050110e` | `exports/NEXUSAI_CORE01_RUN4_BUNDLE_v4.zip` (local, retained) |
| ZIP 6 `manifest.json` | `da5367c347a5e384e4cbeddf9f5461dfae8efc4345d0141cdee71c13a1feeeb1` | `exports/archive_metadata/run4_single_upload/SINGLE_UPLOAD_MANIFEST.json` |
| ZIP 6 `README_RUN4.md` | `7c7b9f6a42227f408e9b851b98006f1dbd68b648559ab3d888660d9d8154046a` | `exports/archive_metadata/run4_single_upload/README_RUN4.md` |
| ZIP 6 resume evidence | `0cb7588d7f2e7afe2e5250dd9381f3c37e1940428cb060477929bb1338523f32` | `exports/archive_metadata/run4_single_upload/evidence/nexusai_run4_resume_smoke_evidence.json` |
| ZIP 6 preflight cell | `62fec3a7265bcf843d262d0241b92c95b623faf721fb7c2f1b981c75b2ea08ef` | `docs/notebooks/COLAB_RUN4_PREFLIGHT_CELL.py` |
| ZIP 7 metadata files | see `ZIP6_ZIP7_MEMBER_AUDIT.json` | `exports/archive_metadata/universal_training_package/` |
| ZIP 7 `nexusai/cloud/*` and `nexusai/models/*` | see audit | `packages/ai-core/cloud/`, `exports/nexusai_core01_kaggle_package/` |
| ZIP 7 `nexusai/core01/*` (except two below) | see audit | `exports/nexusai_core01_kaggle_package/core01/`, `exports/NEXUSAI_COLAB_USER_PACKAGE/transformer.py` |

## Unique content extracted before deletion

| Extracted file | SHA-256 | Size |
|---|---|---:|
| `run4_single_upload/cells/COLAB_RUN4_SINGLE_UPLOAD_CELL.py` | `ad3124f16946d6553e9cb42f894fc7ddd31076b4ee593295f02d965f82bf6a0d` | 19,018 |
| `universal_training_package/source_snapshot/core01/pretraining_driver.py` | `1045f25b7c0a8725f380137a9cf03e67eaa8a56c1283d6ce346d7e7ee4b3812b` | 17,102 |
| `universal_training_package/source_snapshot/docs/notebooks/UNIVERSAL_CLOUD_PREFLIGHT_CELL.py` | `90db6e5c551a607c32a78ff3f6f969ebdb152ce663f71a7aa15a3aa3d2f8c5ed` | 2,056 |

These three files had no byte-identical copy anywhere in the tracked repository.
The two core01 files are older implementations superseded by the active
`packages/ai-core/core01/` versions; they are retained here as historical source.

## Deletion outcome

Both archives were deleted after the checks above. Their content is covered by the
tracked files, local checkpoint/corpus copies, or the extracted files listed here.

## Additional duplicate archive

`exports/nexusai_core01_kaggle_package.zip` (306,348 bytes, SHA-256
`1b0c66f03457eb764b08dacde5594e4093581b2b3f116ad9e3176a97d33be970`) contained 15
members. Fourteen are byte-identical to the tracked directory
`exports/nexusai_core01_kaggle_package/`. The single differing file,
`core01/README.md` (3,182 bytes, SHA-256
`aff37b2f1bff57fe8f713d0a1f7f95eebf171eb5efeb61a5307c7da625542834`), was preserved at
`kaggle_package/core01_README.archive-variant.md`; it differs from the tracked README by
11 bytes. The archive was then deleted as a redundant packaging artifact.

