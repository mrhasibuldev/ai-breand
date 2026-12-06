# Rule-Based Banglish Generator

Deterministic Bengali→Latin transliteration + conversation templates.
No external AI. Output marked `synthetic:true` with full provenance.

- `bn_to_latin.py` — phonetic char map + controlled spelling variants
- `templates.py` — ~20 categories (greeting→planning)
- `generate_banglish.py` — CLI: `--count --seed --out`
- Output schema = existing NexusAI conversation JSONL + `script`, `synthetic`, `transliteration_rule`.

Limitations: transliteration is approximate (not reversible); template data
is synthetic, not human conversation quality. Test: `tests/test_banglish.py`.
