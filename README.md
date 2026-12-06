# AuxGrade — model qualification evidence ledger

Append-only. One JSON record per run. Never overwrite a record; a re-test is a new file.
SHA256SUMS covers the whole tree. Git history is the provenance.

Schema: AuxGrade/1.0. Records live in runs/<MODEL>/.
No secrets, no corpus text — hashes, paths, verdicts, and classifications only.

## Structure

- `suites/agent-profile-compatibility/` — eight multi-discipline profile tests.
- `suites/agent-fault-calibration/` — ten isolated epistemic calibration cases.
- `backfill/` — the temporary corpus-analysis test and its contract.
- `mcp/` — scoped read-only FastMCP server. Registration is proposed in
  `mcp/REGISTRATION.md` but not applied — the live OpenCode config is root-owned.
- `query_ledger.jsonl` — MCP query logs, runtime state, excluded from Git.

## Historical record

`runs/` and `reports/` are the record of the retired single-test era (2026-11-24
to 2026-11-29). They are kept deliberately, not as clutter: the discoveries in
them — model behaviours, verifier defects, testing lessons captured while the
single tests were developed — are what shaped the current suites. Treat them as
the lab notebook of that period, not as current tests or current verdicts.

Owner: Jason Borejszo / Sator. Created 2026-11-25.
