# AuxMemory v2.1 Backfill Toolkit

Working backfill tooling for the v2.1 timestamp backfill.

- `dryrun_matcher.py` — forward corpus/date matcher with in-string date extraction.
- `dryrun_matcher_v2.py` — extended matcher with parent-reference resolution and a bounded day-window fallback.
- `dryrun_matcher_generations.py` — per-generation (v1/v2/v2.1) matcher and residual breakdown.
- `reverse_matcher.py` — independent reverse/supersession pass for diffing against the forward proposals.
- `apply_backfill.py` — bounded batch writer (dry-run by default), fills null fields only, per-record audit, optional before-snapshot.
- `BACKFILL-CONTRACT-DRAFT-20261205.md` — proposed backfill contract (not authority).

Run evidence and dry-run outputs are intentionally not tracked here.
