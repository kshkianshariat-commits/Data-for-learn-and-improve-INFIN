#!/usr/bin/env python3
"""Build a real catalogue of 1,000 large Hugging Face dataset repositories.

Uses only the public Hub metadata API. It does NOT download payloads, and it
never treats a repository's presence as permission to train on its contents.
A dataset qualifies as "large" only when Hub metadata declares >=1M rows or
at least 100 MB of dataset/download bytes. These are screening thresholds,
not proof of usefulness or legal permission.
"""
import argparse, json, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

API = "https://huggingface.co/api/datasets"
QUERIES = [
 "web text corpus", "pretraining corpus", "multilingual text", "English text corpus",
 "Persian Farsi corpus", "Arabic text corpus", "Chinese text corpus", "Hindi text corpus",
 "books corpus", "Wikipedia", "Common Crawl", "scientific papers", "academic papers",
 "math reasoning", "mathematics", "science dataset", "physics chemistry biology",
 "programming code", "software engineering", "code generation", "GitHub code",
 "instruction dataset", "chat conversation", "question answering", "translation",
 "summarization", "image caption", "vision language", "image text", "OCR documents",
 "document understanding", "speech recognition", "ASR speech", "multilingual audio",
 "text to speech", "audio understanding", "video caption", "video understanding",
 "3D assets", "robotics dataset", "geospatial satellite", "time series", "tabular data",
 "medical text", "legal text", "education dataset", "multimodal dataset",
 "human preference dataset", "reinforcement learning environment"
]
LARGE_ROW_TAGS = {
 "size_categories:1M<n<10M", "size_categories:10M<n<100M",
 "size_categories:100M<n<1B", "size_categories:1B<n<10B",
 "size_categories:10B<n<100B", "size_categories:100B<n<1T",
 "size_categories:n>1T"
}
BENCHMARK_WORDS = ("benchmark", "leaderboard", "test-set", "test_set", "eval-only")

def get_json(url, retries=4):
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent":"INFIN-Dataset-Catalog/2.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries-1:
                time.sleep(2 ** attempt)
                continue
            raise
    return []

def bytes_from_card(card):
    values=[]
    def walk(x):
        if isinstance(x, dict):
            for k,v in x.items():
                if k in ("download_size","dataset_size","num_bytes") and isinstance(v,(int,float)):
                    values.append(int(v))
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(card)
    return max(values) if values else None

def row_size(tags):
    for tag in tags:
        if tag in LARGE_ROW_TAGS:
            return tag.split(":",1)[1]
    return None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--target",type=int,default=1000)
    parser.add_argument("--output",default="dataset_catalog_1000.json")
    parser.add_argument("--pause",type=float,default=.35)
    parser.add_argument("--min-downloads",type=int,default=0)
    args=parser.parse_args()

    records={}
    for query in QUERIES:
        params={"search":query,"limit":100,"sort":"downloads","direction":"-1","full":"true"}
        url=API+"?"+urllib.parse.urlencode(params)
        try:
            rows=get_json(url)
        except Exception as error:
            print("WARN",query,str(error))
            continue
        for item in rows:
            repo_id=item.get("id")
            if not repo_id or repo_id in records: continue
            downloads=int(item.get("downloads") or 0)
            if downloads < args.min_downloads: continue
            tags=item.get("tags") or []
            card=item.get("cardData") or {}
            row_category=row_size(tags)
            byte_size=bytes_from_card(card)
            is_large=bool(row_category) or (byte_size is not None and byte_size >= 100_000_000)
            if not is_large: continue

            lower=(repo_id+" "+" ".join(tags)).lower()
            evaluation_only=any(word in lower for word in BENCHMARK_WORDS) or "type:benchmark" in tags
            modalities=[t.split(":",1)[1] for t in tags if t.startswith("modality:")]
            languages=[t.split(":",1)[1] for t in tags if t.startswith("language:")]
            records[repo_id]={
              "id":repo_id,
              "url":"https://huggingface.co/datasets/"+repo_id,
              "discovered_by":query,
              "downloads":downloads,
              "likes":int(item.get("likes") or 0),
              "last_modified":item.get("lastModified"),
              "license":card.get("license"),
              "license_status":"needs_manual_review",
              "row_size_category":row_category,
              "reported_bytes":byte_size,
              "large_data_screen":"passed",
              "modalities":modalities,
              "languages":languages[:80],
              "gated":item.get("gated"),
              "evaluation_only":evaluation_only,
              "training_status":"evaluation_only" if evaluation_only else "not_approved",
              "tags":tags[:100],
              "notes":"Hub metadata discovery only. Audit the full dataset card, upstream licenses, privacy, provenance, splits, duplication and terms before any training use."
            }
            if len(records)>=args.target: break
        print("DISCOVERY",query,"COUNT",len(records),flush=True)
        if len(records)>=args.target: break
        time.sleep(args.pause)

    result={
      "catalog_name":"INFIN Large Dataset Catalog",
      "generated_at":datetime.now(timezone.utc).isoformat(),
      "target":args.target,
      "count":len(records),
      "complete":len(records)>=args.target,
      "source":"Hugging Face public Hub dataset metadata API",
      "screening_rule":"At least 1 million rows by size_categories OR at least 100 MB reported by dataset metadata.",
      "important":"A large dataset is not automatically useful, licensed, safe, or approved for training. No payload files were downloaded.",
      "datasets":list(records.values())[:args.target]
    }
    output=Path(args.output)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("CATALOG_FILE",str(output),"COUNT",result["count"],"COMPLETE",result["complete"],flush=True)
    if not result["complete"]:
        print("WARNING: Hub search did not return 1,000 qualifying repositories. Do not pad the list with fake or duplicate links.",flush=True)

if __name__=="__main__":
    main()
