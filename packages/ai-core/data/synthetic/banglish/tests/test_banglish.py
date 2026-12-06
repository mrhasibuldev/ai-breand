import json, os, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bn_to_latin import bn_to_latin, detect_script, normalize_bengali
import generate_banglish as g

PAIRS = [
    ("আমি ভালো আছি।", "ami bhalo achi"),
    ("তুমি কেমন আছো?", "tumi kemon acho"),
    ("বাংলাদেশের রাজধানী কী?", "bangladesher rajdhani ki"),
]

def test_transliteration_known():
    for bn, expect in PAIRS:
        out, _ = bn_to_latin(bn)
        assert expect.split()[0] in out, (bn, out)

def test_variants_deterministic():
    a, _ = bn_to_latin("আমি ভালো আছি।", 1)
    b, _ = bn_to_latin("আমি ভালো আছি।", 1)
    assert a == b

def test_script_detect():
    assert detect_script("আমি") == "bengali"
    assert detect_script("ami") == "latin"
    assert detect_script("আমি ar ami") == "mixed"

def test_record_schema():
    rec = g.make_record(0, 42, "greeting", "শুভ সকাল", "শুভ সকাল", "Good morning", "Good morning", 0, "banglish")
    for k in ("sample_id","lang","category","conversation_id","messages","provenance","synthetic"):
        assert k in rec, k
    assert rec["synthetic"] is True
    assert rec["provenance"]["source"] == "synthetic_rule_based"
    assert all(m["role"] in ("user","assistant") for m in rec["messages"])

def test_empty_input():
    out, amb = bn_to_latin("")
    assert out == ""

def test_generator_dedup(tmp_path=None):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","generate_banglish.py"),
                        "--count","10","--seed","7","--out",d], check=True, capture_output=True)
        lines = open(os.path.join(d,"banglish_sft_test.jsonl"),encoding="utf-8").read().strip().split("\n")
        hashes = {hashlib.sha256(l.encode()).hexdigest() for l in lines}
        assert len(hashes) == len(lines), "duplicate records generated"
        rec = json.loads(lines[0])
        assert rec["synthetic"] and rec["provenance"]["builder"] == "generate_banglish"
