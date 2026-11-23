# v4 Leakage Audit

- sha256(split_group) ordering, 90/5/5, conversation-group atomic.
- v3 records re-grouped into v4 splits (v3 files remain frozen).
- Paraphrase variants share group; multi-turn scenarios atomic.
- Math subsample deterministic (hash of sample_id) — reproducible.
- Benchmark authored separately, not in training data.
