"""
Model promotion quality gate (B9).

Runs a fixed deterministic probe on a registered model and returns PASS/FAIL
against explicit mechanical thresholds. This is a promotion/CI gate, not an
answer engine: it never generates user-facing text.

Thresholds (per model):
  - empty generation rate        <= 0.20   (24 probes + 6 promotion probes)
  - template-leak rate           <= 0.20   (known template lines / repeated output)
  - unique-output ratio          >= 0.50
  - language script match        >= 0.50   for bn probes
  - arithmetic probe             42 present for "17 + 25"

Run: python evaluation/quality_gate.py [--models ...] [--out ...]
Exit code 0 only if every probed model passes.
"""
import argparse
import json
import os
import re
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.abspath(os.path.join(HERE, os.pardir))
for p in (AI, os.path.join(AI, "models"), os.path.join(AI, "ml-service")):
    if p not in sys.path:
        sys.path.insert(0, p)

PROBES = [
    ("cap_en", "en", "What is the capital of Bangladesh?"),
    ("cap_bn", "bn", "বাংলাদেশের রাজধানী কোন শহর?"),
    ("math", "en", "What is 17 + 25?"),
    ("fruits", "en", "Name three fruits."),
    ("explain", "en", "Explain why the sky looks blue."),
    ("instr", "en", "Reply with exactly the word OK and nothing else."),
]

KNOWN_TEMPLATES = (
    "boil water", "add tea leaves", "1. boil", "2. add tea",
    "yes, {a} studies", "no, that is a contradiction",
)

GEN = dict(do_sample=False, max_new_tokens=24, temperature=1.0,
           top_k=1, top_p=1.0, repetition_penalty=1.1)

THRESHOLDS = dict(max_empty_rate=0.20, max_template_rate=0.20,
                  min_unique_ratio=0.50, min_bn_ratio=0.50)


def _bn_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if "\u0980" <= c <= "\u09FF") / len(letters)


def run_gate(model_id):
    import model_registry as mr
    rec = {"model_id": model_id, "probes": [], "status": "FAIL",
           "reasons": [], "thresholds": THRESHOLDS}
    t0 = time.time()
    try:
        mr.registry.load(model_id, device="cpu")
    except Exception:
        rec["reasons"].append("LOAD_FAILED")
        rec["error"] = traceback.format_exc()
        return rec

    outputs = []
    for pid, lang, prompt in PROBES:
        g = {"id": pid, "language": lang, "prompt": prompt}
        t1 = time.time()
        try:
            txt, _ = mr.registry.generate(model_id, prompt, **GEN)
            g["output"] = txt
            g["latency_s"] = round(time.time() - t1, 2)
            g["empty"] = not bool((txt or "").strip())
            low = (txt or "").lower()
            g["template_leak"] = any(t in low for t in KNOWN_TEMPLATES)
            g["bn_ratio"] = round(_bn_ratio(txt or ""), 3)
            if pid == "math":
                g["math_ok"] = ("42" in (txt or "")) or ("৪২" in (txt or ""))
            if pid == "cap_bn":
                g["language_ok"] = g["bn_ratio"] >= THRESHOLDS["min_bn_ratio"]
        except Exception:
            g["output"] = None
            g["empty"] = True
            g["error"] = traceback.format_exc()
        rec["probes"].append(g)
        outputs.append(g.get("output") or "")

    n = len(rec["probes"])
    rec["metrics"] = {
        "empty_rate": round(sum(1 for g in rec["probes"] if g["empty"]) / n, 3),
        "template_rate": round(sum(1 for g in rec["probes"]
                                  if g.get("template_leak")) / n, 3),
        "unique_ratio": round(len(set(outputs)) / n, 3),
        "math_ok": bool(next(g.get("math_ok") for g in rec["probes"]
                             if g["id"] == "math")),
        "bn_language_ok": bool(next(g.get("language_ok") for g in rec["probes"]
                                    if g["id"] == "cap_bn")),
        "load_s": round(time.time() - t0, 2),
    }
    m = rec["metrics"]
    if m["empty_rate"] > THRESHOLDS["max_empty_rate"]:
        rec["reasons"].append(f"empty_rate {m['empty_rate']} > "
                              f"{THRESHOLDS['max_empty_rate']}")
    if m["template_rate"] > THRESHOLDS["max_template_rate"]:
        rec["reasons"].append(f"template_rate {m['template_rate']} > "
                              f"{THRESHOLDS['max_template_rate']}")
    if m["unique_ratio"] < THRESHOLDS["min_unique_ratio"]:
        rec["reasons"].append(f"unique_ratio {m['unique_ratio']} < "
                              f"{THRESHOLDS['min_unique_ratio']}")
    if not m["math_ok"]:
        rec["reasons"].append("arithmetic probe failed (17 + 25 != 42)")
    if not m["bn_language_ok"]:
        rec["reasons"].append("Bengali script match below threshold")
    rec["status"] = "PASS" if not rec["reasons"] else "FAIL"
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="nexus-core-01,nexus-core-02,"
                    "nexus-core-03,nexus-core-04")
    ap.add_argument("--out", default=os.path.join(
        AI, "eval_reports", "quality_gate_20261207.json"))
    args = ap.parse_args()
    ids = [m.strip() for m in args.models.split(",") if m.strip()]
    report = {"gate": "NexusAI model promotion quality gate (B9)",
              "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "generation_kw": dict(GEN), "models": {}}
    all_pass = True
    for mid in ids:
        rec = run_gate(mid)
        report["models"][mid] = rec
        all_pass = all_pass and rec["status"] == "PASS"
        print(f"{mid}: {rec['status']} {rec.get('metrics')}")
        for r in rec["reasons"]:
            print("   -", r)
    report["overall"] = "PASS" if all_pass else "FAIL"
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("Report:", args.out)
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
