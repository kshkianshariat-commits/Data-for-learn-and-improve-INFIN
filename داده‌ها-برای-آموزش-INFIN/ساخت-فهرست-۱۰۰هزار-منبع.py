#!/usr/bin/env python3
"""Build a 100,000-entry candidate catalogue from public Hugging Face dataset metadata.

This indexes repository links and metadata only; it does not download dataset payloads.
A catalogue entry is a discovery candidate, NOT an approval to train on its contents.
"""
from __future__ import annotations
import argparse
import json
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from huggingface_hub import HfApi

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = Path(__file__).resolve().parent / "فهرست-۱۰۰هزار"
PAGE_SIZE = 1000
RELEVANT_PREFIXES = (
    "task_categories:", "task_ids:", "modality:", "language:",
    "size_categories:", "format:", "library:datasets",
)
BENCHMARK_MARKERS = ("benchmark", "leaderboard", "eval-only", "evaluation-only")
SENSITIVE_REVIEW_MARKERS = (
    "medical", "health", "biometric", "face-recognition", "surveillance",
    "personal-data", "children", "minors",
)

def as_dict(value: Any) -> dict:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    method = getattr(value, "to_dict", None)
    if callable(method):
        try:
            result = method()
            return result if isinstance(result, dict) else {}
        except Exception:
            return {}
    try:
        return dict(value)
    except Exception:
        return {}

def clean_text(value: Any, limit: int = 500) -> str | None:
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text[:limit] if text else None

def extract(info: Any) -> dict | None:
    repo_id = clean_text(getattr(info, "id", None), 300)
    if not repo_id or "/" not in repo_id:
        return None
    if bool(getattr(info, "private", False)) or bool(getattr(info, "disabled", False)):
        return None

    tags = [str(x) for x in (getattr(info, "tags", None) or [])]
    relevant = [t for t in tags if t.startswith(RELEVANT_PREFIXES)]
    # Keep datasets with meaningful ML metadata, rather than arbitrary repositories.
    if not relevant:
        return None

    card = as_dict(getattr(info, "card_data", None))
    downloads = int(getattr(info, "downloads", 0) or 0)
    likes = int(getattr(info, "likes", 0) or 0)
    used_storage = getattr(info, "used_storage", None)
    if used_storage is not None:
        try:
            used_storage = int(used_storage)
        except (TypeError, ValueError):
            used_storage = None

    modalities = sorted({t.split(":", 1)[1] for t in tags if t.startswith("modality:")})
    languages = sorted({t.split(":", 1)[1] for t in tags if t.startswith("language:")})
    tasks = sorted({t.split(":", 1)[1] for t in tags if t.startswith(("task_categories:", "task_ids:"))})
    formats = sorted({t.split(":", 1)[1] for t in tags if t.startswith("format:")})
    sizes = sorted({t.split(":", 1)[1] for t in tags if t.startswith("size_categories:")})
    lower = (repo_id + " " + " ".join(tags)).lower()
    benchmark = any(word in lower for word in BENCHMARK_MARKERS) or "type:benchmark" in tags
    extra_review = any(word in lower for word in SENSITIVE_REVIEW_MARKERS)

    license_name = clean_text(card.get("license"), 100)
    gated = getattr(info, "gated", False)
    last_modified = getattr(info, "last_modified", None)
    if last_modified is not None:
        try:
            last_modified = last_modified.isoformat()
        except Exception:
            last_modified = str(last_modified)

    return {
        "id": repo_id,
        "url": f"https://huggingface.co/datasets/{repo_id}",
        "source": "Hugging Face Hub public dataset metadata",
        "downloads": downloads,
        "likes": likes,
        "last_modified": last_modified,
        "license": license_name,
        "license_status": "manual_card_and_upstream_audit_required",
        "gated": gated,
        "used_storage_bytes": used_storage,
        "modalities": modalities,
        "languages": languages,
        "tasks": tasks,
        "formats": formats,
        "size_categories": sizes,
        "benchmark_or_evaluation_candidate": benchmark,
        "additional_sensitive_data_review": extra_review,
        "metadata_tags": tags[:80],
        "training_status": "not_approved_pending_quality_license_privacy_and_provenance_review",
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=100000)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--shard-size", type=int, default=PAGE_SIZE)
    parser.add_argument("--min-downloads", type=int, default=0)
    parser.add_argument("--max-scan", type=int, default=0,
                        help="0 means keep scanning the public Hub until target or exhaustion")
    parser.add_argument("--resume", action="store_true",
                        help="Preserve existing shards and skip IDs already present")
    args = parser.parse_args()

    if args.target < 1 or args.shard_size < 1:
        parser.error("--target and --shard-size must be positive")

    out = args.output
    if out.exists() and not args.resume:
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    seen: set[str] = set()
    if args.resume:
        for shard in sorted(out.glob("part-*.jsonl")):
            with shard.open("r", encoding="utf-8") as f:
                for line in f:
                    try:
                        seen.add(json.loads(line)["id"])
                    except Exception:
                        continue

    records_in_run = 0
    scanned = 0
    shard_no = 1
    shard_count = 0
    shard_file = None
    shard_path = None
    started = time.time()

    def open_shard(number: int):
        path = out / f"part-{number:03d}.jsonl"
        return path, path.open("a" if args.resume and path.exists() else "w", encoding="utf-8")

    def close_shard():
        nonlocal shard_file
        if shard_file:
            shard_file.flush()
            shard_file.close()
            shard_file = None

    api = HfApi()
    print("Starting public Hub metadata scan; payload files will NOT be downloaded.", flush=True)
    try:
        # The Hub iterator paginates results. limit=None means all public datasets;
        # we stop as soon as the requested number of relevant unique repositories is reached.
        for info in api.list_datasets(
            limit=None,
            sort="downloads",
            expand=["cardData", "downloads", "likes", "lastModified", "gated", "private", "disabled", "usedStorage", "tags"],
        ):
            scanned += 1
            if args.max_scan and scanned > args.max_scan:
                break
            record = extract(info)
            if not record:
                continue
            repo_id = record["id"]
            if repo_id in seen or record["downloads"] < args.min_downloads:
                continue
            seen.add(repo_id)
            if shard_file is None:
                shard_path, shard_file = open_shard(shard_no)
            shard_file.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
            shard_count += 1
            records_in_run += 1

            if shard_count >= args.shard_size:
                close_shard()
                print(f"PROGRESS scanned={scanned} indexed={len(seen)} new={records_in_run}", flush=True)
                shard_no += 1
                shard_count = 0
            if len(seen) >= args.target:
                break
            if scanned % 50000 == 0:
                print(f"HEARTBEAT scanned={scanned} indexed={len(seen)} elapsed={int(time.time()-started)}s", flush=True)
    except KeyboardInterrupt:
        print("Interrupted; writing a partial manifest.", file=sys.stderr)
    finally:
        close_shard()

    total = len(seen)
    complete = total >= args.target
    manifest = {
        "catalog_name": "INFIN 100,000 Dataset Discovery Catalogue",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target_unique_repositories": args.target,
        "unique_repositories_indexed": total,
        "new_records_this_run": records_in_run,
        "complete": complete,
        "scanned_hub_repositories_this_run": scanned,
        "shard_size": args.shard_size,
        "shard_count": len(list(out.glob("part-*.jsonl"))),
        "format": "JSON Lines; one repository record per line; UTF-8",
        "source": "Hugging Face Hub public dataset metadata API via huggingface_hub iterator",
        "selection": "Public, enabled dataset repositories with at least one ML-relevant metadata tag: task, modality, language, size, data format, or datasets-library tag.",
        "important_limitations": [
            "This is a discovery catalogue, not a quality-certified training corpus.",
            "A repository URL is not a direct download URL and some repositories may be gated or unavailable.",
            "Metadata tags and storage size can be missing or inaccurate; every dataset card and upstream source must be checked.",
            "License, privacy, consent, provenance, duplication, contamination, harmful-content and split checks are mandatory before training.",
            "Benchmark/evaluation candidates must remain out of training data to prevent evaluation leakage.",
            "No dataset payloads or model weights were downloaded."
        ],
        "z_ai_instruction": "Read manifest.json, then all part-*.jsonl shards in numeric order. Treat every record as an unapproved candidate until its card, license, provenance, privacy, quality, duplicates and evaluation contamination have been audited."
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
