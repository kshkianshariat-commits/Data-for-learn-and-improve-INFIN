#!/usr/bin/env python3
"""Index every publicly listed Hugging Face dataset repository.

This writes unique repository page URLs only. It does not download data payloads
and does not certify that any repository is useful, safe, licensed, or trainable.
The Hub iterator is exhausted (limit=None); we do not stop at an arbitrary target.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from huggingface_hub import HfApi

REPO_ID_RE = re.compile(r"^\S+/\S+$")

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--shard-size", type=int, default=25000)
    parser.add_argument("--minimum-target", type=int, default=1_000_000)
    parser.add_argument("--api-timeout", type=int, default=60)
    args = parser.parse_args()
    if args.shard_size < 1:
        parser.error("--shard-size must be positive")

    out: Path = args.output
    out.mkdir(parents=True, exist_ok=True)
    # Start clean so that each manifest describes one complete enumeration.
    for old in out.glob("part-*.txt"):
        old.unlink()
    for old_name in ("manifest.json", "index.txt"):
        old = out / old_name
        if old.exists():
            old.unlink()

    db_path = Path("/tmp") / f"infin-hf-dataset-ids-{os.getpid()}.sqlite3"
    if db_path.exists():
        db_path.unlink()
    db = sqlite3.connect(db_path)
    db.execute("CREATE TABLE seen (repo_id TEXT PRIMARY KEY)")
    db.commit()

    total = 0
    duplicates = 0
    invalid = 0
    shard_number = 0
    shard_count = 0
    shard_file = None
    shard_hash = None
    shard_path = None
    shards: list[dict] = []
    started = time.monotonic()
    completed = False
    error_text = None
    checkpoint_every = 100_000

    def close_shard() -> None:
        nonlocal shard_file, shard_hash, shard_path, shard_count
        if shard_file is None:
            return
        shard_file.flush()
        shard_file.close()
        if shard_path is not None and shard_hash is not None:
            shards.append({
                "file": shard_path.name,
                "count": shard_count,
                "sha256": shard_hash.hexdigest(),
                "url": (
                    "https://github.com/kshkianshariat-commits/KianAI-mobile/blob/main/"
                    + "داده‌ها-برای-آموزش-INFIN/فهرست-تمام-دیتاست‌های-HF/"
                    + shard_path.name
                )
            })
        shard_file = None
        shard_hash = None
        shard_path = None
        shard_count = 0

    def open_shard() -> None:
        nonlocal shard_number, shard_file, shard_hash, shard_path
        shard_number += 1
        shard_path = out / f"part-{shard_number:04d}.txt"
        shard_file = shard_path.open("w", encoding="utf-8", newline="\n")
        shard_hash = hashlib.sha256()

    api = HfApi()
    print("Enumerating ALL publicly listed dataset repositories via limit=None.", flush=True)
    print("Only repository URLs will be stored; dataset payloads are not downloaded.", flush=True)

    try:
        # Official Hugging Face Hub iterator automatically follows API pagination.
        # token=False makes the scope explicit: publicly listed repositories only.
        for item in api.list_datasets(limit=None, token=False):
            repo_id: Any = getattr(item, "id", None)
            if not isinstance(repo_id, str) or not REPO_ID_RE.fullmatch(repo_id):
                invalid += 1
                continue
            try:
                cur = db.execute("INSERT OR IGNORE INTO seen(repo_id) VALUES (?)", (repo_id,))
                if cur.rowcount == 0:
                    duplicates += 1
                    continue
            except sqlite3.Error:
                invalid += 1
                continue

            if shard_file is None:
                open_shard()
            url = f"https://huggingface.co/datasets/{repo_id}\n"
            shard_file.write(url)
            shard_hash.update(url.encode("utf-8"))
            shard_count += 1
            total += 1

            if shard_count >= args.shard_size:
                close_shard()
            if total % checkpoint_every == 0:
                db.commit()
                print(
                    f"PROGRESS unique={total} duplicates={duplicates} "
                    f"invalid={invalid} elapsed={int(time.monotonic()-started)}s",
                    flush=True
                )
        completed = True
    except KeyboardInterrupt:
        error_text = "Interrupted by user or runner; catalogue is partial."
        print(error_text, file=sys.stderr, flush=True)
    except Exception as exc:
        error_text = f"{type(exc).__name__}: {exc}"
        print("Enumeration stopped with an error: " + error_text, file=sys.stderr, flush=True)
    finally:
        close_shard()
        db.commit()
        db.close()
        try:
            db_path.unlink(missing_ok=True)
        except OSError:
            pass

    elapsed = round(time.monotonic() - started, 2)
    index_path = out / "index.txt"
    index_path.write_text(
        "\n".join(s["file"] for s in shards) + ("\n" if shards else ""),
        encoding="utf-8"
    )
    manifest = {
        "catalog_name": "INFIN - all publicly listed Hugging Face dataset repository links",
        "generated_at_utc": utc_now(),
        "source": "Hugging Face Hub public dataset listing API via huggingface_hub.HfApi.list_datasets",
        "enumeration": "limit=None; anonymous/public listing; iterator consumed until exhaustion or error",
        "enumeration_complete": completed,
        "minimum_target": args.minimum_target,
        "minimum_target_reached": total >= args.minimum_target,
        "unique_dataset_repository_links": total,
        "duplicate_ids_skipped": duplicates,
        "invalid_ids_skipped": invalid,
        "shard_size": args.shard_size,
        "shard_count": len(shards),
        "elapsed_seconds": elapsed,
        "index_file": "index.txt",
        "shards": shards,
        "error": error_text,
        "scope_and_limitations": [
            "This is a point-in-time index of publicly listed dataset repository pages returned by the Hub API.",
            "It is not a list of private repositories and does not include deleted or otherwise unlisted repositories.",
            "Some repositories may be gated; their pages are indexed but access may require approval.",
            "A repository link is not a direct download link and does not mean the dataset is useful or suitable for model training.",
            "No dataset payload files were downloaded.",
            "Every candidate still requires review of its dataset card, actual files, license and upstream rights, privacy and consent, provenance, data quality, duplicates, contamination, and evaluation split leakage.",
            "Keep benchmarks and test/evaluation data out of training corpora."
        ],
        "z_ai_instruction": (
            "Read manifest.json and index.txt, then process every listed part-*.txt file. "
            "Verify the total unique URL count independently. Treat each URL as an unapproved "
            "candidate until its content, license, privacy, provenance and quality are audited."
        )
    }
    write_json(out / "manifest.json", manifest)
    print(json.dumps({k: manifest[k] for k in (
        "enumeration_complete", "minimum_target_reached",
        "unique_dataset_repository_links", "duplicate_ids_skipped",
        "shard_count", "elapsed_seconds", "error"
    )}, ensure_ascii=False, indent=2), flush=True)

    # A partial output is still committed by workflow for inspection, but manifest
    # will never label it complete unless the API iterator was exhausted normally.
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
