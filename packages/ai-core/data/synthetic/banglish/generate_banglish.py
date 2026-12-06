#!/usr/bin/env python3
"""Rule-based Banglish/Bengali/English conversational data generator.

Produces JSONL in the existing NexusAI conversation schema:
  {sample_id, id, lang, category, task, conversation_id, split_group,
   messages[], provenance{builder,seed,source}, quality{status,review_method},
   script, synthetic, transliteration_rule?}

Deterministic: same seed -> same output. No external AI. All output marked
synthetic. Output capped for safety; use --count for controlled size.
"""
import argparse
import hashlib
import json
import os
import sys
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bn_to_latin import bn_to_latin, detect_script
from templates import TEMPLATES, MULTI_TURN_PAIRS

GENERATOR_NAME = "generate_banglish"
GENERATOR_VERSION = "1.0.0"
RULE_VERSION = "bn_latin_v1"


def make_record(idx, seed, cat, u_bn, a_bn, u_en, a_en, variant, lang_mode):
    """Build one conversation record. lang_mode selects output language mix."""
    conv_id = f"bg{seed % 100000:05d}_{idx:05d}"
    msgs = []
    script = "bengali"
    if lang_mode in ("banglish", "mixed"):
        u_bn_l, _ = bn_to_latin(u_bn, variant)
        a_bn_l, _ = bn_to_latin(a_bn, variant)
    else:
        u_bn_l, a_bn_l = u_bn, a_bn

    if lang_mode == "en":
        u_text, a_text = u_en, a_en
        script = "latin"
    elif lang_mode == "bn":
        u_text, a_text = u_bn, a_bn
        script = "bengali"
    elif lang_mode == "banglish":
        u_text, a_text = u_bn_l, a_bn_l
        script = "latin"
    else:  # mixed: alternate scripts per turn
        u_text, a_text = u_bn_l, a_bn
        script = "mixed"

    msgs.append({"role": "user", "content": u_text})
    msgs.append({"role": "assistant", "content": a_text})
    lang_label = {"bn": "bn", "en": "en", "banglish": "banglish", "mixed": "mixed"}[lang_mode]
    rid = f"{cat}:{lang_label}:{idx}"
    rec = {
        "sample_id": rid, "id": rid, "lang": lang_label, "category": cat,
        "task": cat, "conversation_id": conv_id, "split_group": conv_id,
        "messages": msgs,
        "script": script, "synthetic": True,
        "provenance": {
            "builder": GENERATOR_NAME, "version": GENERATOR_VERSION,
            "seed": seed, "source": "synthetic_rule_based",
            "template_id": f"tpl:{cat}:{idx % len(TEMPLATES)}",
            "transliteration_rule": RULE_VERSION if lang_mode in ("banglish", "mixed") else None,
            "variant_idx": variant if lang_mode == "banglish" else None,
        },
        "quality": {"status": "generated_unreviewed", "review_method": "rule_based"},
    }
    return rec


def gen_multi_turn(idx, seed, variant):
    """Two-turn conversation from MULTI_TURN_PAIRS via templates pairing."""
    base = TEMPLATES[[i for i, t in enumerate(TEMPLATES) if t[0] == "multi_turn"][0] % len(TEMPLATES)]
    conv_id = f"bgmt{seed % 100000:05d}_{idx:05d}"
    u1, _ = bn_to_latin(base[1], variant); a1, _ = bn_to_latin(base[2], variant)
    u2, _ = bn_to_latin(MULTI_TURN_PAIRS[0][1], variant); a2, _ = bn_to_latin(MULTI_TURN_PAIRS[0][2], variant)
    rec = {
        "sample_id": f"multi_turn:banglish:{idx}", "id": f"multi_turn:banglish:{idx}",
        "lang": "banglish", "category": "multi_turn", "task": "multi_turn",
        "conversation_id": conv_id, "split_group": conv_id, "script": "latin",
        "synthetic": True,
        "messages": [
            {"role": "user", "content": u1}, {"role": "assistant", "content": a1},
            {"role": "user", "content": u2}, {"role": "assistant", "content": a2},
        ],
        "provenance": {"builder": GENERATOR_NAME, "version": GENERATOR_VERSION,
                       "seed": seed, "source": "synthetic_rule_based",
                       "template_id": "tpl:multi_turn_pair", "transliteration_rule": RULE_VERSION},
        "quality": {"status": "generated_unreviewed", "review_method": "rule_based"},
    }
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=50, help="records per language mode")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "out"))
    ap.add_argument("--min-free-mb", type=int, default=100)
    args = ap.parse_args()

    import shutil
    free_mb = shutil.disk_usage(args.out if os.path.isdir(args.out) else os.path.dirname(args.out) or ".").free // (1024 * 1024)
    if free_mb < args.min_free_mb:
        print(f"ABORT: free disk {free_mb}MB < {args.min_free_mb}MB", file=sys.stderr); sys.exit(2)

    os.makedirs(args.out, exist_ok=True)
    rng = random.Random(args.seed)
    stats = {"records": 0, "bytes": 0, "by_lang": {}, "by_category": {}, "dup_hashes": set()}
    out_path = os.path.join(args.out, "banglish_sft_test.jsonl")

    with open(out_path, "w", encoding="utf-8") as f:
        idx = 0
        for cat, u_bn, a_bn, u_en, a_en in TEMPLATES:
            for variant in range(3):  # canonical + 2 variant passes
                for mode in ("bn", "en", "banglish", "mixed"):
                    if idx >= args.count * 4:
                        break
                    rec = make_record(idx, args.seed, cat, u_bn, a_bn, u_en, a_en, variant, mode)
                    line = json.dumps(rec, ensure_ascii=False)
                    h = hashlib.sha256(line.encode()).hexdigest()
                    if h in stats["dup_hashes"]:
                        continue
                    stats["dup_hashes"].add(h)
                    f.write(line + "\n")
                    idx += 1
                    stats["records"] += 1
                    stats["bytes"] += len(line.encode()) + 1
                    stats["by_lang"][rec["lang"]] = stats["by_lang"].get(rec["lang"], 0) + 1
                    stats["by_category"][cat] = stats["by_category"].get(cat, 0) + 1
                if idx >= args.count * 4:
                    break
            if idx >= args.count * 4:
                break
        # a few multi-turn records
        for i in range(min(10, args.count // 5 + 1)):
            rec = gen_multi_turn(idx + i, args.seed + i, variant=i % 3)
            line = json.dumps(rec, ensure_ascii=False)
            h = hashlib.sha256(line.encode()).hexdigest()
            if h not in stats["dup_hashes"]:
                stats["dup_hashes"].add(h)
                f.write(line + "\n")
                stats["records"] += 1
                stats["bytes"] += len(line.encode()) + 1
                stats["by_lang"]["banglish"] = stats["by_lang"].get("banglish", 0) + 1
                stats["by_category"]["multi_turn"] = stats["by_category"].get("multi_turn", 0) + 1

    manifest = {
        "generator": GENERATOR_NAME, "version": GENERATOR_VERSION,
        "seed": args.seed, "rule_version": RULE_VERSION,
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "output_file": os.path.basename(out_path),
        "records": stats["records"], "bytes": stats["bytes"],
        "by_lang": stats["by_lang"], "by_category": stats["by_category"],
        "synthetic": True,
        "note": "Template+rule based synthetic data; NOT human conversation quality.",
    }
    with open(os.path.join(args.out, "generation_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
