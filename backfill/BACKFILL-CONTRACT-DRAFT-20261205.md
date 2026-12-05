# AuxMemory v2.1 backfill contract - DRAFT

Status: PROPOSED, not authority. Owner approval required before any write.
Date: 2026-12-05. Evidence base: live AuxMemory, 1,262 records (ids 1-1277, 15 gaps).

## 1. Scope

Populate the 11 v2.1 fields on existing records without changing any other field:

source_date, source_timestamp_original, source_timestamp_sast, source_timezone_or_offset,
source_timestamp_confidence, source_timestamp_precision, source_event_at, recorded_at,
chat_started_at, chat_thread_title, chat_thread_key.

## 2. Observed evidence

- 1,043 records have a full YYYY-MM-DD date inside `source_ref`.
- 1 record has YYYY-MM only; 5 have a year only; 213 have no date.
- `source_date` is null on every record; `chat_thread_title` is null on every record.
- 349 records have chat/session/thread wording in `source_ref`.
- `created_at` ranges 2026-05-04 to 2026-12-05, so it exists as an ingestion timestamp.
- Allowed enums (DB constraints):
  confidence = exact_from_corpus | date_only_from_corpus | chat_start_fallback |
  imported_from_filename | inferred_low_confidence | unknown
  precision = exact_timestamp | minute_precision | hour_precision | day_precision |
  month_precision | year_precision | date_only | unknown

## 3. Proposed field mapping (needs owner approval)

| Field | Evidence | Rule |
|---|---|---|
| source_timestamp_original | source_ref / notes | the literal matched text, e.g. "2026-06-13" |
| source_date | full date only | populate only from a full YYYY-MM-DD match; partial dates stay null |
| source_timezone_or_offset | project convention | "+02:00" only when the source implies SAST; else null |
| source_timestamp_sast | source_date | date at 00:00 +02:00, precision day_precision (convention) |
| source_timestamp_confidence | evidence strength | full date -> exact_from_corpus; month/year -> inferred_low_confidence; none -> unknown |
| source_timestamp_precision | evidence strength | full date -> day_precision; month -> month_precision; year -> year_precision; none -> unknown |
| source_event_at | message-level evidence | stay null unless a record cites an event time |
| recorded_at | created_at | set to created_at (ingestion time) if approved |
| chat_started_at / chat_thread_title / chat_thread_key | chat provenance | stay null until chat evidence exists |

Never overwrite a non-null value. Never infer a day from a month or year.

## 4. Open owner decisions

1. Is `source_date` full-date-only (1,043 records), or should partial dates populate other fields while source_date stays null?
2. Is midnight SAST an acceptable convention for `source_timestamp_sast` when only a date is known?
3. Should `recorded_at` be `created_at`?
4. Should the 213 no-date records simply get confidence `unknown` and all fields null?
5. Do we backfill chat fields at all in this pass?

## 5. Required tooling before execution

1. A batch backfill tool: bounded batch, per-record audit row, idempotent, skips non-null targets, owner-approved once per batch.
2. A dry-run that writes a report (id, field, current, proposed, evidence, confidence) and changes nothing.
3. A before-snapshot (export of the affected rows) for rollback.
4. Acceptance: `memory_stats` null counts equal the expected remainder, the dry-run report matches the applied changes exactly, and 10 random records are re-derived by hand from their evidence.

## 6. Verification commands

- Before: `memory_stats().v21_null_counts` (currently all equal to the record count).
- Dry run: inspect the report; no DB change.
- After: null counts for source_date must equal records with no full date; all other fields per the approved mapping.

## 7. Corpus matching rules (added 2026-12-05 after live measurement)

Measured evidence:
- Only 1 record has a date-prefixed title; 1,043 have a date inside `source_ref`.
- The corpus has 94 conversations over 81 distinct days; 9 days hold 2-4 conversations.

Rules:
1. **Join key:** the date in `source_ref` first, then a similarity tie-breaker against the corpus
   conversation (title/content). A date alone is not unique.
2. **Ambiguity is reported, never guessed:** if a date maps to several conversations and the
   tie-breaker cannot decide, leave the fields null and list the record in `ambiguous.json`.
3. **Per-step attribution:** every record is resolved from its own provenance, including every
   superseded predecessor in a supersession chain. Never propagate the final record's timestamp
   backwards or forwards along `supersedes_id`.
4. **Export dates are not conversation dates:** when the only date is a batch/export date, use
   confidence `date_only_from_corpus` (or `imported_from_filename`), not `exact_from_corpus`.
5. **Turn-level time:** when the export identifies the exact turn, prefer that turn's
   `create_time` over the conversation's `create_time`; record which was used.

## 8. Re-anchor gate before review (added 2026-12-05)

Failure observed in small-context runs: a context compression event occurs at review time, the
anchors that validate the artifacts are lost, and the review fails even though the work was done.

Required contract step, before any review or acceptance of a batch:

1. Every artifact must carry its own anchors: memory id, corpus path, conversation id, turn id,
   and the evidence hash. Anchors live in the artifact, not only in the conversation.
2. Before review, re-validate each anchor: read the artifact's anchor block, retrieve only the
   identified source records or turns, and verify ids or hashes against the artifact provenance.
3. If re-anchoring fails, mark the artifact UNVERIFIED and stop the affected review. Do not
   reconstruct from memory and do not approve on the strength of a summary.
4. Re-anchoring is not new discovery or a new analysis phase; it restores the working state and
   returns to the validation step.
5. A batch is not accepted on a model's recollection of its own earlier work, only on re-anchored
   evidence.

This mirrors the anchor-validity rule in candidate #1274 and keeps the review honest after
compression.
