#!/usr/bin/env python3
"""Dry-run matcher: map AuxMemory records to ChatGPT export turns.

Read-only: issues SELECTs through the Memory Vault /query endpoint and writes
report files only. Never updates the database.
"""
import collections, datetime, json, pathlib, re, urllib.request
from zoneinfo import ZoneInfo

API = "http://127.0.0.1:8787/query"
EXPORTS = [
    pathlib.Path("/home/growstore/Documents/OpenCode/ChatGPT Export/export-analysis/extracted/conversations.json"),
    pathlib.Path("/home/growstore/Documents/Auxilium/AI/ChatGPT/GPTPlus/conversations-000.json"),
    pathlib.Path("/home/growstore/Documents/Auxilium/AI/ChatGPT/GPTPlus/conversations-001.json"),
]
OUT = pathlib.Path("/home/growstore/Documents/SATOR/backfill/dryrun-v2-20261205")
TZ = ZoneInfo("Africa/Johannesburg")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
COMPACT = re.compile(r"(?<!\d)(\d{4})(\d{2})(\d{2})(?!\d)")


def extract_date(text):
    """Most precise date in a string: dashed YYYY-MM-DD first, then compact YYYYMMDD."""
    if not text:
        return None
    m = DATE.search(text)
    if m:
        return m.group(0)
    for y, mo, da in COMPACT.findall(text):
        if 1 <= int(mo) <= 12 and 1 <= int(da) <= 31 and 2000 <= int(y) <= 2100:
            return f"{y}-{mo}-{da}"
    return None
FIELDS = ["source_date", "source_timestamp_original", "source_timestamp_sast",
          "source_timezone_or_offset", "source_timestamp_confidence",
          "source_timestamp_precision", "recorded_at", "chat_started_at",
          "chat_thread_title", "chat_thread_key"]


def query(sql, limit=1000):
    body = json.dumps({"sql": sql, "limit": limit}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))["rows"]


def fetch_records():
    rows, last = [], 0
    EXTRA_TEXT = "notes, left(context, 400) as context_text, revision_requirements, left(content, 400) as content_text, search_aliases"
    cols = ", ".join(FIELDS) + ", " + EXTRA_TEXT
    while True:
        page = query(f"select id, title, source_ref, left(content, 400) as snippet, created_at, {cols} "
                     f"from memory_item where id > {last} order by id limit 1000")
        rows += page
        if len(page) < 1000:
            return rows
        last = page[-1]["id"]


def load_corpus():
    convs, seen = [], set()
    load_registry(convs, seen)
    items = []
    for path in EXPORTS:
        if not path.is_file():
            continue
        data = json.load(path.open())
        items.extend(data if isinstance(data, list) else data.get("conversations", []))
    for c in items:
        cid = c.get("conversation_id") or c.get("id")
        if cid in seen:
            continue
        seen.add(cid)
        created = c.get("create_time")
        if not created:
            continue
        turns = []
        for node in (c.get("mapping") or {}).values():
            msg = node.get("message") or {}
            ct = msg.get("create_time")
            parts = (msg.get("content") or {}).get("parts") or []
            text = " ".join(str(x) for x in parts if isinstance(x, str))
            if ct and text.strip():
                turns.append({"id": msg.get("id"), "time": ct, "text": text[:500]})
        turns.sort(key=lambda t: t["time"])
        convs.append({"id": cid,
                      "day": datetime.datetime.fromtimestamp(created, TZ).date(),
                      "create_time": created, "title": c.get("title") or "",
                      "turns": turns})
    load_opencode_sessions(convs, seen)
    return convs


REGISTRY = pathlib.Path("/home/growstore/Documents/OpenCode/New Chat Corpus/EVIDENCE_REFERENCE_REGISTRY.jsonl")


def load_registry(convs, seen):
    """Authoritative corpus registry: one line per message with its own timestamp."""
    if not REGISTRY.is_file():
        return
    groups = {}
    with REGISTRY.open() as fh:
        for line in fh:
            if not line.strip():
                continue
            e = json.loads(line)
            cid = e.get("conversation_id")
            if not cid:
                continue
            g = groups.setdefault(cid, {"title": e.get("conversation_title") or "", "turns": [], "folder": None})
            if g["folder"] is None and e.get("message_index"):
                g["folder"] = str(pathlib.Path(e["message_index"]).parent)
            ts = e.get("timestamp")
            if ts:
                g["turns"].append({"id": e.get("native_id"), "time": ts, "text": ""})
    for cid, g in groups.items():
        if cid in seen:
            continue
        seen.add(cid)
        turns = sorted(g["turns"], key=lambda x: x["time"])
        if not turns:
            continue
        convs.append({"id": cid,
                      "day": datetime.datetime.fromtimestamp(turns[0]["time"], TZ).date(),
                      "create_time": turns[0]["time"], "title": g["title"], "turns": turns,
                      "folder": g.get("folder")})


OPENCODE_SESSIONS = pathlib.Path("/home/growstore/Documents/OpenCode/V1_Sessions/october-v2-fixed/sessions-v2.json")


def load_opencode_sessions(convs, seen):
    if not OPENCODE_SESSIONS.is_file():
        return
    data = json.load(OPENCODE_SESSIONS.open())
    for entry in data.get("sessions", []):
        ses = entry.get("session") or {}
        cid = ses.get("id")
        created = ses.get("time_created")
        if not cid or not created or cid in seen:
            continue
        seen.add(cid)
        turns = []
        for msg in entry.get("messages", []):
            t = msg.get("time_created")
            if t:
                turns.append({"id": msg.get("id"), "time": t / 1000,
                              "text": json.dumps(msg.get("data"))[:400]})
        turns.sort(key=lambda x: x["time"])
        convs.append({"id": cid,
                      "day": datetime.datetime.fromtimestamp(created / 1000, TZ).date(),
                      "create_time": created / 1000, "title": ses.get("title") or "",
                      "turns": turns})


TEXT_CACHE = {}


def ensure_turn_text(conv):
    """Attach message text to a registry conversation's turns, once."""
    if conv["id"] in TEXT_CACHE or not conv.get("folder"):
        return
    TEXT_CACHE[conv["id"]] = True
    path = REGISTRY.parent / conv["folder"] / "messages.jsonl"
    if not path.is_file():
        return
    texts = {}
    with path.open() as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            msg = row.get("message") or {}
            parts = (msg.get("content") or {}).get("parts") or []
            text = " ".join(str(x) for x in parts if isinstance(x, str))
            if row.get("native_id") and text:
                texts[row["native_id"]] = text[:500]
    for t in conv["turns"]:
        t["text"] = texts.get(t["id"], "")


DATE_CANDIDATE_FIELDS = ("source_ref", "title", "notes", "context_text", "content_text",
                         "revision_requirements", "search_aliases", "created_at", "updated_at")


PARENT_REF = re.compile(r"(?:addendum|addition|update|follow[- ]?up|continuation|appendix)\s+(?:to|of)?\s*#?(\d+)", re.IGNORECASE)


def parent_id(record):
    m = PARENT_REF.search(record.get("title") or "")
    return int(m.group(1)) if m else None


def candidate_dates(record):
    """All dates anywhere in a record, as lookup keys (never as the value to write)."""
    seen = []
    for field in DATE_CANDIDATE_FIELDS:
        value = record.get(field)
        if not value:
            continue
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        d = extract_date(str(value))
        if d and d not in [x[1] for x in seen]:
            seen.append((field, d))
    return seen


PROBE_FIELDS = ("title", "snippet", "notes", "concept", "rationale", "context_text",
                "doctrine_output", "constraints", "applies_to", "revision_requirements",
                "search_aliases")


def probe_text(record):
    parts = []
    for field in PROBE_FIELDS:
        v = record.get(field)
        if isinstance(v, (dict, list)):
            v = json.dumps(v, ensure_ascii=False)
        if v:
            parts.append(str(v))
    return " ".join(parts)


def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]{4,}", (text or "").lower())}


def score(a, b):
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def iso(epoch):
    return datetime.datetime.fromtimestamp(epoch, TZ).isoformat()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = fetch_records()
    convs = load_corpus()
    by_day = collections.defaultdict(list)
    for c in convs:
        by_day[c["day"].isoformat()].append(c)
    by_id = {c["id"]: c for c in convs}

    proposals, ambiguous, no_date, no_match = [], [], [], []
    modes = collections.Counter()
    for r in records:
        probe = probe_text(r)
        chosen, matched_by = None, None
        parent = parent_id(r)
        if parent:
            parent_rec = next((x for x in records if x["id"] == parent), None)
            if parent_rec:
                r = dict(r, source_ref=parent_rec.get("source_ref") or r["source_ref"])
                r["__parent__"] = parent
        date_candidates = candidate_dates(r)
        chosen_day = None
        for _field, day in date_candidates:
            if by_day.get(day):
                chosen_day = day
                break
        if chosen_day is None:
            for _field, day in date_candidates:
                dt = datetime.date.fromisoformat(day)
                for offset in range(1, 4):
                    for delta in (-offset, offset):
                        alt = (dt + datetime.timedelta(days=delta)).isoformat()
                        if by_day.get(alt):
                            chosen_day = alt
                            break
                    if chosen_day:
                        break
                if chosen_day:
                    break
        day = chosen_day
        if day:
            cands = by_day.get(day, [])
            if len(cands) == 1:
                chosen, matched_by = cands[0], "date"
            elif cands:
                ranked = sorted(((score(probe, f'{c["title"]} ' + " ".join(t["text"] for t in c["turns"][:3])), c["id"])
                                 for c in cands), reverse=True)
                if ranked[0][0] == 0 or (len(ranked) > 1 and ranked[1][0] == ranked[0][0]):
                    ambiguous.append({"id": r["id"], "day": day,
                                      "candidates": [x[1] for x in ranked[:5]],
                                      "scores": [round(x[0], 3) for x in ranked[:5]]})
                    continue
                chosen, matched_by = by_id[ranked[0][1]], "date+similarity"
        if chosen is None:
            ranked = sorted(((score(probe, c["title"]), c["id"]) for c in convs), reverse=True)
            if ranked and ranked[0][0] >= 0.35 and (len(ranked) == 1 or ranked[1][0] < ranked[0][0] - 0.05):
                chosen, matched_by = by_id[ranked[0][1]], "title"
            else:
                (no_date if not day else no_match).append(r["id"])
                continue

        ensure_turn_text(chosen)
        turn = max(chosen["turns"], key=lambda t: score(r["snippet"] or r["title"], t["text"]), default=None)
        turn_score = score(r["snippet"] or r["title"], turn["text"]) if turn else 0.0
        paired = turn if turn and turn_score > 0.05 else None
        stamp = paired["time"] if paired else chosen["create_time"]
        dt = datetime.datetime.fromtimestamp(stamp, TZ)
        if paired:
            confidence = "exact_from_corpus"
        elif matched_by == "title":
            confidence = "inferred_low_confidence"
        else:
            confidence = "chat_start_fallback"
        modes[matched_by] += 1
        proposals.append({
            "id": r["id"],
            "matched_by": matched_by,
            "changes": {
                "source_timestamp_original": dt.strftime("%Y-%m-%d %H:%M:%S %z"),
                "source_date": dt.date().isoformat(),
                "source_timestamp_sast": dt.isoformat(),
                "source_timezone_or_offset": dt.strftime("%z"),
                "source_timestamp_confidence": confidence,
                "source_timestamp_precision": "exact_timestamp" if paired else "unknown",
                "recorded_at": r["created_at"],
                "chat_started_at": iso(chosen["create_time"]),
                "chat_thread_title": chosen["title"] or None,
                "chat_thread_key": chosen["id"],
            },
            "anchor": {"conversation_id": chosen["id"],
                       "turn_id": paired["id"] if paired else None,
                       "turn_similarity": round(turn_score, 3)},
        })

    for name, data in (("proposals.jsonl", proposals), ("ambiguous.json", ambiguous),
                       ("no_date.json", no_date), ("no_match.json", no_match)):
        if name.endswith(".jsonl"):
            with (OUT / name).open("w") as fh:
                for x in data:
                    fh.write(json.dumps(x) + "\n")
        else:
            (OUT / name).write_text(json.dumps(data, indent=2) + "\n")

    stats = {
        "records": len(records),
        "proposals": len(proposals),
        "proposals_with_turn": sum(1 for x in proposals if x["anchor"]["turn_id"]),
        "proposals_chat_start_only": sum(1 for x in proposals if not x["anchor"]["turn_id"]),
        "matched_by": dict(modes),
        "ambiguous": len(ambiguous),
        "no_date": len(no_date),
        "no_match": len(no_match),
        "corpus_conversations": len(convs),
        "corpus_turns": sum(len(c["turns"]) for c in convs),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))

if __name__ == "__main__":
    main()
