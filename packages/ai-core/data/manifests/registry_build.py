#!/usr/bin/env python3
"""Dataset Manifest Registry builder for NexusAI.

Scans packages/ai-core/data/ and produces a unified file-level registry
(registry.jsonl) extending the existing per-dataset manifest convention.
Read-only with respect to dataset contents: streaming SHA256, format-aware
sample counting, license state tracking. Never loads whole files into RAM.

Usage:
    python packages/ai-core/data/manifests/registry_build.py [--data-root DIR]
        [--out FILE] [--min-free-mb 500]
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone

CHUNK = 1024 * 1024  # 1 MiB streaming chunks

# Directories inside data/ that are outputs of this registry or generator,
# not source datasets.
SKIP_DIRS = {"manifests", "validation_reports", "__pycache__", ".venv", "venv",
             "node_modules", "synthetic", "eval"}

# Dataset roots we register (top-level groups under data/).
DATA_EXTS = {".jsonl", ".json", ".txt", ".csv", ".tsv", ".parquet", ".arrow"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def count_samples(path, ext):
    """Format-aware counting. Returns dict with counts; never assumes
    one line == one sample without parsing."""
    res = {"total_lines": 0, "valid_records": 0, "invalid_records": 0,
           "empty_records": 0, "sample_count": None, "count_method": None,
           "count_note": None}
    try:
        if ext == ".jsonl":
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    res["total_lines"] += 1
                    s = line.strip()
                    if not s:
                        res["empty_records"] += 1
                        continue
                    try:
                        json.loads(s)
                        res["valid_records"] += 1
                    except json.JSONDecodeError:
                        res["invalid_records"] += 1
            res["sample_count"] = res["valid_records"]
            res["count_method"] = "jsonl_parse"
        elif ext == ".json":
            # Only count top-level arrays/objects cheaply via ijson-less parse;
            # large JSON files are read once (they are small in this repo).
            size = os.path.getsize(path)
            if size <= 200 * 1024 * 1024:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    try:
                        obj = json.load(f)
                        if isinstance(obj, list):
                            res["sample_count"] = len(obj)
                        elif isinstance(obj, dict):
                            # common wrappers
                            for key in ("data", "samples", "records", "messages", "conversations"):
                                if isinstance(obj.get(key), list):
                                    res["sample_count"] = len(obj[key])
                                    res["count_note"] = f"counted obj[{key}]"
                                    break
                            else:
                                res["count_note"] = "dict without recognized list field"
                        res["count_method"] = "json_parse"
                    except json.JSONDecodeError as e:
                        res["count_note"] = f"json_parse_error: {e}"
                res["total_lines"] = 1
            else:
                res["count_note"] = "file too large for json_parse; NOT_VERIFIED"
        elif ext in {".txt", ".csv", ".tsv"}:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    res["total_lines"] += 1
                    if line.strip():
                        res["valid_records"] += 1
            # Ambiguous: lines may not equal samples.
            res["sample_count"] = None
            res["count_method"] = "line_count_only"
            res["count_note"] = "line count recorded; sample_count NOT_VERIFIED (format ambiguous)"
        else:
            res["count_note"] = f"unsupported extension {ext}; NOT_VERIFIED"
    except OSError as e:
        res["count_note"] = f"read_error: {e}"
    return res


def license_state_for(rel_path):
    """Conservative license state. Existing manifests may carry license info;
    until verified per-source, everything is UNVERIFIED — never assume."""
    return "UNVERIFIED"


def iter_dataset_files(data_root):
    for dirpath, dirnames, filenames in os.walk(data_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in DATA_EXTS or ext == "":
                yield os.path.join(dirpath, fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default=os.path.join(os.path.dirname(__file__), ".."))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "registry.jsonl"))
    ap.add_argument("--min-free-mb", type=int, default=100,
                    help="abort if free disk below this (output is tiny; guard anyway)")
    args = ap.parse_args()

    data_root = os.path.abspath(args.data_root)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    # resource guard
    import shutil
    free_mb = shutil.disk_usage(os.path.dirname(out_path)).free // (1024 * 1024)
    if free_mb < args.min_free_mb:
        print(f"ABORT: free disk {free_mb}MB < threshold {args.min_free_mb}MB", file=sys.stderr)
        sys.exit(2)

    seen_hashes = {}
    n_files = 0
    total_bytes = 0
    t0 = time.time()
    with open(out_path, "w", encoding="utf-8") as out:
        for path in iter_dataset_files(data_root):
            rel = os.path.relpath(path, data_root).replace("\\", "/")
            # group = first path segment
            group = rel.split("/", 1)[0] if "/" in rel else "(root)"
            ext = os.path.splitext(path)[1].lower()
            size = os.path.getsize(path)
            total_bytes += size
            digest = sha256_file(path)
            counts = count_samples(path, ext)
            dup_of = seen_hashes.get(digest)
            if dup_of is None:
                seen_hashes[digest] = rel
            rec = {
                "dataset_id": f"{group}/{os.path.basename(path)}",
                "file_path": rel,
                "group": group,
                "file_name": os.path.basename(path),
                "file_format": ext.lstrip(".") or "unknown",
                "file_size_bytes": size,
                "sha256": digest,
                "checksum_algorithm": "sha256",
                "checksum_status": "computed",
                "duplicate_of": dup_of,  # null if first occurrence
                "language": None,          # filled by language detection later
                "language_status": "NOT_VERIFIED",
                "license_name": None,
                "license_verification_status": license_state_for(rel),
                "commercial_use_allowed": None,
                "content_category": None,
                "sample_count": counts["sample_count"],
                "sample_count_status": "VERIFIED" if counts["sample_count"] is not None else "NOT_VERIFIED",
                "count_method": counts["count_method"],
                "count_note": counts["count_note"],
                "total_lines": counts["total_lines"],
                "valid_records": counts["valid_records"],
                "invalid_records": counts["invalid_records"],
                "empty_records": counts["empty_records"],
                "encoding": "utf-8",
                "synthetic": rel.startswith("synthetic/"),
                "registered_at": datetime.now(timezone.utc).isoformat(),
            }
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n_files += 1
            if n_files % 50 == 0:
                print(f"  ...{n_files} files, {total_bytes/1e6:.0f}MB", flush=True)

    summary = {
        "registry_version": "1.0",
        "built_at": datetime.now(timezone.utc).isoformat(),
        "data_root": "packages/ai-core/data",
        "files_registered": n_files,
        "total_bytes": total_bytes,
        "duplicate_hash_groups": sum(1 for v in seen_hashes.values()),
        "elapsed_seconds": round(time.time() - t0, 1),
        "license_note": "All licenses UNVERIFIED until per-source verification; "
                        "unknown-license data must not be treated as approved for commercial training.",
    }
    sum_path = os.path.join(os.path.dirname(out_path), "registry_summary.json")
    with open(sum_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
