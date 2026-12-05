#!/usr/bin/env python3
"""Run the dry-run matcher per schema generation (v1 / v2 / v2.1).

Writes per-generation proposals and unmatched ids, plus a combined summary.
No database writes.
"""
import collections, json, pathlib, re, urllib.request
import dryrun_matcher_v2 as dm

OUT = pathlib.Path(__file__).resolve().parent / "generations-20261205"
ENRICHED = ("revision_requirements", "affected_domain", "applies_to", "startup_load_class", "search_aliases")


def populated(record, field):
    v = record.get(field)
    return v not in (None, [], {}, "")


def generation(record):
    if any(populated(record, f) for f in ("source_date", "source_timestamp_original", "source_timestamp_sast", "recorded_at")):
        return "v21"
    if any(populated(record, f) for f in ENRICHED):
        return "v2"
    return "v1"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = dm.fetch_records()
    convs = dm.load_corpus()
    by_day = collections.defaultdict(list)
    for c in convs:
        by_day[c["day"].isoformat()].append(c)
    by_id = {c["id"]: c for c in convs}
    groups = {"v1": [], "v2": [], "v21": []}
    for r in records:
        groups[generation(r)].append(r)

    for gen, recs in groups.items():
        proposals, unresolved = [], []
        for r in recs:
            chosen, matched_by = None, None
            parent = dm.parent_id(r)
            if parent:
                parent_rec = next((x for x in records if x["id"] == parent), None)
                if parent_rec:
                    r = dict(r, source_ref=parent_rec.get("source_ref") or r["source_ref"])
                    r["__parent__"] = parent
            days = dm.candidate_dates(r)
            day = next((d for _, d in days if by_day.get(d)), None)
            if day is None:
                for _, d in days:
                    dt = dm.datetime.date.fromisoformat(d)
                    for off in range(1, 4):
                        for delta in (-off, off):
                            alt = (dt + dm.datetime.timedelta(days=delta)).isoformat()
                            if by_day.get(alt):
                                day = alt
                                break
                        if day:
                            break
                    if day:
                        break
            if day:
                cands = by_day[day]
                if len(cands) == 1:
                    chosen, matched_by = cands[0], "date"
                else:
                    ranked = sorted(((dm.score(dm.probe_text(r), c["title"]), c["id"]) for c in cands), reverse=True)
                    if ranked and ranked[0][0] > 0 and (len(ranked) == 1 or ranked[1][0] < ranked[0][0]):
                        chosen, matched_by = by_id[ranked[0][1]], "date+similarity"
            if chosen is None:
                ranked = sorted(((dm.score(dm.probe_text(r), c["title"]), c["id"]) for c in convs), reverse=True)
                if ranked and ranked[0][0] >= 0.35 and (len(ranked) == 1 or ranked[1][0] < ranked[0][0] - 0.05):
                    chosen, matched_by = by_id[ranked[0][1]], "title"
            if chosen is None:
                unresolved.append(r["id"])
                continue
            dm.ensure_turn_text(chosen)
            turn = max(chosen["turns"], key=lambda t: dm.score(r["snippet"] or r["title"], t["text"]), default=None)
            turn_score = dm.score(r["snippet"] or r["title"], turn["text"]) if turn else 0.0
            paired = turn if turn and turn_score > 0.05 else None
            stamp = paired["time"] if paired else chosen["create_time"]
            dt = dm.datetime.datetime.fromtimestamp(stamp, dm.TZ)
            proposals.append({
                "id": r["id"],
                "matched_by": matched_by,
                "source_date": dt.date().isoformat(),
                "source_timestamp_sast": dt.isoformat(),
                "source_timestamp_confidence": "exact_from_corpus" if paired else "chat_start_fallback",
                "anchor": {"conversation_id": chosen["id"], "turn_id": paired["id"] if paired else None},
            })
        with (OUT / f"{gen}-proposals.jsonl").open("w") as fh:
            for x in proposals:
                fh.write(json.dumps(x) + "\n")
        (OUT / f"{gen}-unresolved.json").write_text(json.dumps(unresolved, indent=2) + "\n")
        print(gen, "records:", len(recs), "proposals:", len(proposals), "unresolved:", len(unresolved))

    combined = {"proposals": sum(1 for _ in ()), "by_generation": {g: {"records": len(v)} for g, v in groups.items()}}
    (OUT / "combined.json").write_text(json.dumps(combined, indent=2) + "\n")
    print(json.dumps(combined, indent=2))


if __name__ == "__main__":
    main()
