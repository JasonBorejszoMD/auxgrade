#!/usr/bin/env python3
"""Apply v2.1 backfill proposals in bounded batches. Never overwrites non-null fields.

Usage:
  apply_backfill.py --dsn <dsn> --proposals proposals.jsonl [--batch-size 5] [--apply] [--snapshot DIR]
Without --apply it is a dry run: it reports what would change and writes nothing.
"""
import argparse, collections, json, pathlib, sys

import psycopg
from psycopg.rows import dict_row

FIELDS = ["source_date", "source_timestamp_original", "source_timestamp_sast",
          "source_timezone_or_offset", "source_timestamp_confidence",
          "source_timestamp_precision", "recorded_at", "chat_started_at",
          "chat_thread_title", "chat_thread_key"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dsn", required=True)
    ap.add_argument("--proposals", required=True)
    ap.add_argument("--batch-size", type=int, default=5)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--snapshot", default=None)
    args = ap.parse_args()

    proposals = [json.loads(l) for l in pathlib.Path(args.proposals).read_text().splitlines() if l.strip()]
    todo = []
    skipped_nonnull = 0
    with psycopg.connect(args.dsn, row_factory=dict_row) as conn:
        cols = ", ".join(FIELDS)
        for prop in proposals:
            cur = conn.execute(f"select {cols} from memory_item where id = %s", (prop["id"],)).fetchone()
            if cur is None:
                continue
            changes = {k: v for k, v in prop["changes"].items()
                       if k in FIELDS and v is not None and cur[k] is None}
            if not changes:
                skipped_nonnull += 1
                continue
            todo.append({"id": prop["id"], "changes": changes,
                         "anchor": prop.get("anchor"), "before": {k: cur[k].isoformat() if hasattr(cur[k], "isoformat") else cur[k] for k in changes}})

        print(json.dumps({"proposals": len(proposals), "pending": len(todo),
                          "skipped_nonnull": skipped_nonnull, "apply": args.apply}, indent=2))
        if not args.apply:
            return

        if args.snapshot:
            snap = pathlib.Path(args.snapshot)
            snap.mkdir(parents=True, exist_ok=True)
            (snap / "before.jsonl").write_text("".join(json.dumps(x) + "\n" for x in todo))

        applied = 0
        for start in range(0, len(todo), args.batch_size):
            batch = todo[start:start + args.batch_size]
            with conn.transaction():
                for item in batch:
                    sets = ", ".join(f"{k} = %({k})s" for k in item["changes"])
                    params = dict(item["changes"], id=item["id"])
                    conn.execute(f"update memory_item set {sets}, updated_at = now() where id = %(id)s", params)
                    conn.execute(
                        "insert into memory_audit (memory_id, action, actor, notes) values (%s, %s, %s, %s)",
                        (item["id"], "backfill_v21", "backfill-script",
                         json.dumps({"fields": sorted(item["changes"]), "anchor": item["anchor"]})))
                    applied += 1
            print(f"batch {start // args.batch_size + 1}: applied {len(batch)}")
        print(json.dumps({"applied": applied}))


if __name__ == "__main__":
    main()
