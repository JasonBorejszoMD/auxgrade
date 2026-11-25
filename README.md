# AuxGrade — model qualification evidence ledger

Append-only. One JSON record per run. Never overwrite a record; a re-test is a new file.
SHA256SUMS covers the whole tree. Git history is the provenance.

Schema: AuxGrade/1.0. Records live in runs/<MODEL>/. Contracts in contracts/.
No secrets, no corpus text — hashes, paths, verdicts, and classifications only.

A scoped read-only FastMCP server lives in mcp/. Its registration is proposed in
mcp/REGISTRATION.md but not applied — the live OpenCode config is root-owned.
MCP query logs (query_ledger.jsonl) are runtime state, excluded from Git.

Owner: Jason Borejszo / Sator. Created 2026-11-25.
