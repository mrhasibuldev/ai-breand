# Dataset Manifest Registry

`registry_build.py` scans `packages/ai-core/data/` and emits `registry.jsonl`
(one record per file) + `registry_summary.json`. Read-only over dataset
contents: streaming SHA256 (1MiB chunks), format-aware sample counting
(JSONL parse / JSON top-level array / line-count-only for ambiguous text),
license state (all `UNVERIFIED` until per-source verification), duplicate
detection via hash (`duplicate_of` field — never deletes).

Rebuild: `python packages/ai-core/data/manifests/registry_build.py`
