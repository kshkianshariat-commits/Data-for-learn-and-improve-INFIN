#!/usr/bin/env python3
"""
INFIN dataset catalogue builder.
Collects metadata and direct dataset links from the public Hugging Face Hub API.
It does NOT download dataset payloads and does NOT approve any dataset for training.
"""
import argparse, json, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone

API = "https://huggingface.co/api/datasets"
QUERIES = [
 "text corpus","web text","multilingual","Persian","Farsi","Arabic","English",
 "code","programming","software engineering","math","mathematics","reasoning",
 "science","academic papers","instruction","conversation","chat","preference",
 "image caption","vision language","image text","OCR","document understanding",
 "speech","audio","ASR","TTS","multilingual speech","video","video caption",
 "3D","robotics","geospatial","time series","tabular","question answering",
 "education","books","encyclopedia","translation","summarization","synthetic data"
]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"INFIN-Dataset-Catalog/1.0 (metadata discovery; no payload download)"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return json.load(r)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--target",type=int,default=500)
    p.add_argument("--per-query",type=int,default=100)
    p.add_argument("--output",default="dataset_catalog_500.json")
    p.add_argument("--pause",type=float,default=0.25)
    a=p.parse_args()
    records={}
    for q in QUERIES:
        if len(records)>=a.target: break
        params={"search":q,"limit":min(max(a.per_query,1),100),"sort":"downloads","direction":"-1","full":"true"}
        url=API+"?"+urllib.parse.urlencode(params)
        try:
            rows=get_json(url)
        except Exception as e:
            print("WARN",q,str(e))
            time.sleep(1.0)
            continue
        for x in rows:
            rid=x.get("id")
            if not rid or rid in records: continue
            card=x.get("cardData") or {}
            tags=x.get("tags") or []
            records[rid]={
              "id":rid,
              "url":"https://huggingface.co/datasets/"+rid,
              "discovered_by":q,
              "downloads":x.get("downloads"),
              "likes":x.get("likes"),
              "last_modified":x.get("lastModified"),
              "created_at":x.get("createdAt"),
              "gated":x.get("gated"),
              "disabled":x.get("disabled",False),
              "license":card.get("license"),
              "language_tags":[t for t in tags if t.startswith("language:")],
              "modality_tags":[t for t in tags if any(k in t.lower() for k in ["audio","image","video","text","3d"])],
              "task_tags":[t for t in tags if t.startswith("task_categories:") or t.startswith("task_ids:")],
              "tags":tags[:80],
              "license_status":"needs_manual_review",
              "training_status":"not_approved",
              "notes":"Metadata discovery only. Review dataset card, upstream licenses, privacy, provenance, splits and terms before any use."
            }
            if len(records)>=a.target: break
        print(f"{q}: {len(records)}/{a.target}")
        time.sleep(a.pause)
    result={
      "catalog_name":"INFIN Dataset Discovery Catalog",
      "generated_at":datetime.now(timezone.utc).isoformat(),
      "target":a.target,
      "count":len(records),
      "source":"Hugging Face public Hub dataset metadata API",
      "important":"This is a discovery catalogue, not a training approval list. No data payloads were downloaded.",
      "datasets":list(records.values())
    }
    with open(a.output,"w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print("Wrote",a.output,"records:",len(records))
    if len(records)<a.target:
        print("NOTICE: fewer than target records were found; rerun later or add search queries.")
if __name__=="__main__": main()
