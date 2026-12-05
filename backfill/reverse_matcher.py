#!/usr/bin/env python3
"""Reverse pass: resolve records by following parent/supersession references.

Independent of the forward matcher. Never overwrites a non-null field and never
guesses an ambiguous match. Reads via the /query endpoint; writes report files only.
"""
import collections, json, pathlib, re, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API = "http://127.0.0.1:8787/query"
OUT = pathlib.Path(__file__).resolve().parent / "reverse-20261205"
PARENT = re.compile(r"(?:addendum|addition|update|follow[- ]?up|continuation|appendix)\s+(?:to|of)?\s*#?(\d+)", re.I)
TZ = ZoneInfo("Africa/Johannesburg")


def query(sql, limit=1000):
    req = urllib.request.Request(API, data=json.dumps({"sql": sql, "limit": limit}).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))["rows"]


def fetch_all():
    cols = ("id, title, source_ref, supersedes_id, created_at, updated_at, "
            "source_date, source_timestamp_original, source_timestamp_sast, "
            "source_timezone_or_offset, source_timestamp_confidence, source_timestamp_precision, "
            "source_event_at, recorded_at, chat_started_at, chat_thread_title, chat_thread_key")
    rows, last = [], 0
    while True:
        page = query(f"select {cols} from memory_item where id > {last} order by id limit 1000")
        rows += page
        if len(page) < 1000:
            return rows
        last = page[-1]["id"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = fetch_all()
    by_id = {r["id"]: r for r in rows}
    resolved = []
    unresolved = []
    for r in rows:
        if r["source_date"] is not None:
            continue
        chain, seen = [], set()
        cur = r
        while cur and cur.get("supersedes_id") and cur["supersedes_id"] not in seen:
            seen.add(cur["supersedes_id"])
            chain.append(cur["supersedes_id"])
            cur = by_id.get(cur["supersedes_id"])
        target = cur or r
        if target["source_date"] is not None:
            resolved.append({"id": r["id"], "resolved_via": "supersession",
                             "source_date": target["source_date"], "chain": chain})
        else:
            unresolved.append(r["id"])

    (OUT / "resolved_supersession.json").write_text(json.dumps(resolved, indent=2) + "\n")
    (OUT / "unresolved_supersession.json").write_text(json.dumps(unresolved, indent=2) + "\n")
    stats = {"records": len(rows), "already_dated": sum(1 for r in rows if r["source_date"] is not None),
             "resolved_via_supersession": len(resolved), "unresolved": len(unresolved)}
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
