# AuxGrade — model qualification evidence ledger

Append-only. One JSON record per run. Never overwrite a record; a re-test is a new file.
SHA256SUMS covers the whole tree. Git history is the provenance.

Schema: AuxGrade/1.0. Records live in runs/<MODEL>/. Contracts in contracts/.
No secrets, no corpus text — hashes, paths, verdicts, and classifications only.

Owner: Jason Borejszo / Sator. Created 2026-11-25.
