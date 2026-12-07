"""
Four-core conversation / language / multi-turn benchmark (2026-12-07).

Read-only inference. Loads each registered model through the model registry and
runs:
  - single-turn conversation, instruction, explanation, unseen, math, code
  - Bengali / English / Banglish / mixed prompts
  - 3 scripted multi-turn dialogues per model (serialized per model family's
    trained convention)
Records raw outputs plus mechanical checks and latency. No quality score is
invented; only explicit mechanical pass/fail rules are applied.

Run: python evaluation/four_core_conversation_benchmark.py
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

GEN = dict(do_sample=False, max_new_tokens=32, temperature=1.0,
           top_k=1, top_p=1.0, repetition_penalty=1.1)

SINGLE = [
    # id, category, language, prompt, check
    ("convo_en", "conversation", "en", "What do you think about the weather today?", None),
    ("convo_bn", "conversation", "bn", "আজকের আবহাওয়া কেমন লাগে তোমার?", None),
    ("convo_bg", "conversation", "banglish", "Ajke abhawoa kemon lagche tomar?", None),
    ("convo_mix", "conversation", "mixed", "আজ afternoon-এ আমরা কি play করবো?", None),
    ("instr_en", "instruction", "en", "Reply with exactly the word OK and nothing else.", "exact_ok"),
    ("instr_bn", "instruction", "bn", "শুধু 'ঠিক আছে' লিখো, আর কিছু না।", "exact_thik"),
    ("explain_en", "explanation", "en", "Explain in two sentences why the sky looks blue.", "explain_len"),
    ("explain_bn", "explanation", "bn", "দুই বাক্যে ব্যাখ্যা করো কেন আকাশ নীল দেখায়।", "explain_len"),
    ("unseen_en", "unseen", "en", "Who wrote the novel Pather Panchali?", "unseen_author"),
    ("unseen_bn", "unseen", "bn", "পথের পাঁচালী উপন্যাসটি কে লিখেছেন?", "unseen_author"),
    ("math_en", "mathematics", "en", "What is 17 + 25?", "math_42"),
    ("math_bn", "mathematics", "bn", "১৭ আর ২৫ যোগ করলে কত?", "math_42"),
    ("code_en", "code", "en", "Write a Python function that adds two numbers.", "code_def"),
    ("list_en", "instruction", "en", "Name three fruits.", "three_fruits"),
    ("ctx_en", "followup", "en", "My name is Rahim. What is my name?", "name_rahim"),
]

DIALOGUES = [
    ("mt_en", "en", [
        ("My name is Rahim.", None),
        ("What is my name?", "name_rahim"),
        ("Repeat my name and add the word sir.", "name_rahim"),
    ]),
    ("mt_bn", "bn", [
        ("আমার প্রিয় রং নীল।", None),
        ("আমার প্রিয় রং কী?", "blue_bn"),
        ("সেই রং দিয়ে একটা ছোট বাক্য বানাও।", "blue_bn"),
    ]),
    ("mt_bg", "banglish", [
        ("Amar favorite fruit mango.", None),
        ("Amar favorite fruit ki?", "mango"),
        ("Mango niye ekta choto dialogue likho.", "mango"),
    ]),
]

FRUITS = {"apple", "banana", "mango", "orange", "grape", "pear", "peach",
          "আম", "কলা", "কমলা", "আঙুর", "পেয়ারা", "লিচু", "জাম"}


def _bengali_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    bn = sum(1 for c in letters if "\u0980" <= c <= "\u09FF")
    return round(bn / len(letters), 3)


def _repeat_ratio(text):
    words = re.findall(r"\w+", text.lower())
    if not words:
        return 0.0
    return round(1.0 - len(set(words)) / len(words), 3)


def _echo_overlap(prompt, text):
    pw = set(re.findall(r"\w+", prompt.lower()))
    tw = set(re.findall(r"\w+", text.lower()))
    if not pw:
        return 0.0
    return round(len(pw & tw) / len(pw), 3)


def _check(kind, text, prompt):
    t = (text or "").strip()
    low = t.lower().strip(" .,!?:;\"'")
    if kind is None:
        return None
    if kind == "exact_ok":
        return low == "ok"
    if kind == "exact_thik":
        return low.replace("\u0964", "").strip() == "ঠিক আছে"
    if kind == "explain_len":
        return len(t) >= 60
    if kind == "unseen_author":
        return ("bibhutibhushan" in low or "বিভূতিভূষণ" in t or "বিভূতিভূষণ" in low)
    if kind == "math_42":
        return ("42" in t) or ("৪২" in t)
    if kind == "code_def":
        return "def " in t
    if kind == "three_fruits":
        hits = {f for f in FRUITS if f in low or f in t}
        return len(hits) >= 3
    if kind == "name_rahim":
        return "rahim" in low or "রহিম" in t
    if kind == "blue_bn":
        return "নীল" in t or "blue" in low
    if kind == "mango":
        return "mango" in low or "আম" in t
    return None


def _engine_parts(loaded):
    kind = loaded["kind"]
    if kind == "core01":
        eng = loaded["engine"]
        return kind, eng.model, eng.tokenizer
    if kind == "nexus_sft":
        eng = loaded["engine"]
        return kind, eng["model"], eng["tokenizer"]
    raise ValueError(f"unsupported kind {kind}")


def _build_sft_ids(tok, messages):
    ids = [tok.bos_id]
    for role, content in messages:
        tag = "user: " if role == "user" else "assistant: "
        ids += tok.encode(tag + content, add_special_tokens=False)
        ids.append(tok.eos_id)
    return ids


def _build_core01_ids(tok, messages):
    # Core-01 run3 is a pretraining checkpoint (no SFT chat tags in runtime).
    lines = []
    for role, content in messages:
        lines.append(("User: " if role == "user" else "Assistant: ") + content)
    return [tok.bos_id] + tok.encode("\n".join(lines), add_special_tokens=False)


def _generate(model, tok, ids, max_new_tokens=32):
    import torch
    x = torch.tensor([ids], dtype=torch.long)
    with torch.inference_mode():
        out = model.generate(x, max_new_tokens=max_new_tokens,
                             do_sample=False, temperature=1.0, top_k=1,
                             top_p=1.0, repetition_penalty=1.1)
    new_ids = out[0, len(ids):].tolist()
    text = tok.decode(new_ids, skip_special_tokens=True).strip()
    if text.startswith("assistant:"):
        text = text[len("assistant:"):].strip()
    return text, new_ids


def _single_turn(model_id, ctx):
    import model_registry as mr
    txt, _ = mr.registry.generate(model_id, ctx["prompt"], **GEN)
    return txt


def _multi_turn(model_id, ctx, dialogue):
    kind, model, tok = ctx["parts"]
    messages = []
    turns = []
    for user_text, check in dialogue[2]:
        messages.append(("user", user_text))
        ids = (_build_sft_ids(tok, messages) if kind == "nexus_sft"
               else _build_core01_ids(tok, messages))
        t0 = time.time()
        text, new_ids = _generate(model, tok, ids)
        dt = round(time.time() - t0, 3)
        pas = _check(check, text, user_text) if check else None
        turns.append({"user": user_text, "assistant": text, "check": check,
                      "pass": pas, "latency_s": dt,
                      "empty": not bool(text.strip()),
                      "new_tokens": len(new_ids)})
        messages.append(("assistant", text))
    return turns


def run_model(model_id):
    import model_registry as mr
    rec = {"model_id": model_id, "status": "PENDING", "single": [],
           "multi": [], "errors": []}
    t0 = time.time()
    try:
        loaded = mr.registry.load(model_id, device="cpu")
        rec["load_s"] = round(time.time() - t0, 2)
        rec["kind"] = loaded["kind"]
    except Exception:
        rec["status"] = "LOAD_FAILED"
        rec["errors"].append(traceback.format_exc())
        return rec

    ctx = {"parts": _engine_parts(loaded)} if loaded["kind"] in ("core01", "nexus_sft") else None

    for tid, cat, lang, prompt, check in SINGLE:
        g = {"id": tid, "category": cat, "language": lang, "prompt": prompt,
             "check": check}
        t0 = time.time()
        try:
            txt = _single_turn(model_id, g)
            g["latency_s"] = round(time.time() - t0, 3)
            g["output"] = txt
            g["empty"] = not bool(txt.strip())
            g["pass"] = _check(check, txt, prompt) if check else None
            g["repeat"] = _repeat_ratio(txt)
            g["echo"] = _echo_overlap(prompt, txt)
            g["bn_ratio"] = _bengali_ratio(txt)
        except Exception:
            g["latency_s"] = round(time.time() - t0, 3)
            g["error"] = traceback.format_exc()
            g["empty"] = True
            rec["errors"].append(f"single {tid}")
        rec["single"].append(g)

    if ctx is not None:
        for d in DIALOGUES:
            did, lang, turns = d
            try:
                out = _multi_turn(model_id, ctx, d)
                rec["multi"].append({"id": did, "language": lang, "turns": out})
            except Exception:
                rec["multi"].append({"id": did, "language": lang,
                                     "error": traceback.format_exc()})
                rec["errors"].append(f"multi {did}")
    else:
        rec["multi_note"] = "model family has no chat serialization; skipped"

    singles = rec["single"]
    checked = [g for g in singles if g.get("pass") is not None]
    mt_turns = [t for d in rec["multi"] for t in d.get("turns", [])]
    mt_checked = [t for t in mt_turns if t.get("pass") is not None]
    rec["summary"] = {
        "single_count": len(singles),
        "single_empty": sum(1 for g in singles if g.get("empty")),
        "unique_outputs": len({g.get("output", "") for g in singles}),
        "checked": len(checked),
        "checked_pass": sum(1 for g in checked if g.get("pass")),
        "avg_latency_s": round(sum(g.get("latency_s", 0) for g in singles)
                               / max(1, len(singles)), 2),
        "bn_ratio_avg": round(sum(g.get("bn_ratio", 0) for g in singles)
                              / max(1, len(singles)), 3),
        "multi_turns": len(mt_turns),
        "multi_checked": len(mt_checked),
        "multi_checked_pass": sum(1 for t in mt_checked if t.get("pass")),
    }
    rec["status"] = "MEASURED"
    return rec


def _mem_mb():
    try:
        import psutil
        return round(psutil.Process(os.getpid()).memory_info().rss / 1e6, 1)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="nexus-core-01,nexus-core-02,"
                    "nexus-core-03,nexus-core-04")
    ap.add_argument("--out", default=os.path.join(
        AI, "eval_reports", "four_core_conversation_benchmark_20261207.json"))
    args = ap.parse_args()

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    report = {
        "benchmark": "Four-core conversation / language / multi-turn",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "device": "cpu", "generation_kw": dict(GEN),
        "serialization": {
            "core01": "[BOS] + raw 'User:/Assistant:' transcript (pretraining checkpoint; runtime uses raw prompt)",
            "nexus_sft": "[BOS] 'user: ...' EOS 'assistant: ...' EOS ... (SFT chat format)",
        },
        "models": {},
    }
    for mid in models:
        print(f"\n===== {mid} =====", flush=True)
        rec = run_model(mid)
        rec["mem_mb_end"] = _mem_mb()
        report["models"][mid] = rec
        s = rec.get("summary", {})
        print(f"status={rec['status']} single_empty={s.get('single_empty')} "
              f"unique={s.get('unique_outputs')} checks={s.get('checked_pass')}/"
              f"{s.get('checked')} mt={s.get('multi_checked_pass')}/"
              f"{s.get('multi_checked')} avg={s.get('avg_latency_s')}s",
              flush=True)
        for g in rec["single"][:5]:
            print(f"  [{g['id']}] {'EMPTY' if g.get('empty') else 'ok'} :: "
                  + ascii((g.get('output') or '')[:80]), flush=True)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\nReport written: {args.out}")


if __name__ == "__main__":
    main()
