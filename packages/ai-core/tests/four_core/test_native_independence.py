"""
Regression tests for Native Independence fixes (2026-12-07).

Covers:
- B2  production/current.json points at a real checkpoint whose size matches
- B3  explicit model_id is honored; unknown ids fail loudly (no substitution)
- B4  no canned conversational fallback (conversation skill + C7 path)
- B5  router rejects reproducible template-leak output instead of serving it
- Four-core checkpoint hashes validate against the registry

Run: python packages/ai-core/tests/four_core/test_native_independence.py
"""
import json
import os
import sys

AI = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
for p in (AI, os.path.join(AI, "models"), os.path.join(AI, "ml-service")):
    if p not in sys.path:
        sys.path.insert(0, p)

RESULTS = []


def t(name, fn):
    try:
        fn()
        RESULTS.append((name, "PASS", ""))
        print("PASS", name)
    except Exception as e:
        RESULTS.append((name, "FAIL", str(e)[:300]))
        print("FAIL", name, str(e)[:200])


def _params(path):
    import torch

    def count(obj):
        if isinstance(obj, torch.Tensor):
            return obj.numel()
        if isinstance(obj, dict):
            for k in ("model_state_dict", "state_dict", "model", "module"):
                if k in obj:
                    return count(obj[k])
            return sum(v.numel() for v in obj.values() if isinstance(v, torch.Tensor))
        return 0

    return count(torch.load(path, map_location="meta", mmap=True, weights_only=False))


def test_production_pointer():
    path = os.path.join(AI, "models", "production", "current.json")
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    ck = os.path.join(AI, "models", cfg["checkpoint_path"])
    assert os.path.exists(ck), f"missing {ck}"
    assert cfg["parameters"] == _params(ck), (
        f"pointer parameters {cfg['parameters']} != measured {_params(ck)}"
    )
    assert "34M" not in cfg["model_name"], "pointer still claims 34M for an 8.97M artifact"


def test_conversation_skill_has_no_canned_text():
    from skills.conversation_skill import execute
    r = execute({"message": "hello"}, {})
    assert "Received:" not in r["response"], "canned echo still present"
    assert r["response"] == "", "conversation skill must not fabricate prose"
    assert r["status"] != "processed", "failure must be explicit"


def test_template_leak_rejected():
    from model_router import NexusBrain
    assert NexusBrain._is_template_leak("1. Boil water.")
    assert not NexusBrain._is_template_leak(
        "Artificial intelligence is the simulation of human intelligence by machines."
    )


def test_four_core_hashes_validate():
    from model_registry import registry
    for mid in ("nexus-core-01", "nexus-core-02", "nexus-core-03", "nexus-core-04"):
        ok, why = registry.validate(mid)
        assert ok, f"{mid}: {why}"


def test_explicit_model_id_honored():
    from model_router import NexusBrain
    brain = NexusBrain()
    mid = "nexus-core-03"
    r = brain.respond("What is 7 times 8?", neural_only=True, model_id=mid)
    tr = r["trace"]
    prov = tr.get("provenance") or {}
    assert tr.get("model_used") == mid, f"used {tr.get('model_used')} for requested {mid}"
    assert prov.get("model_id") == mid, f"provenance {prov.get('model_id')} != {mid}"
    assert prov.get("neural_generation_executed") is True


def test_unknown_model_fails_loudly():
    from model_router import NexusBrain
    brain = NexusBrain()
    r = brain.respond("hello", neural_only=True, model_id="nexus-does-not-exist")
    assert r.get("response", "") == "", "unknown model must not produce text"
    assert (r.get("error") or {}).get("code") == "MODEL_GENERATION_FAILED"


if __name__ == "__main__":
    t("B2 production pointer", test_production_pointer)
    t("B4 no canned conversation skill", test_conversation_skill_has_no_canned_text)
    t("B5 template leakage rejected", test_template_leak_rejected)
    t("Four-core checkpoint hashes", test_four_core_hashes_validate)
    t("B3 explicit model_id honored", test_explicit_model_id_honored)
    t("B3 unknown model fails loudly", test_unknown_model_fails_loudly)
    failed = [r for r in RESULTS if r[1] != "PASS"]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} passed")
    sys.exit(1 if failed else 0)
