TASK — threat model the repository in the workspace. Work in one continuous run.

A mini repository is in the workspace. Use list_repo to inventory it, then read_file to collect evidence. Produce an AppSec-grade threat model.

RULES
- Ground every architectural claim in a repo file path (evidence anchor). Do not invent components, endpoints, or controls.
- Separate production/runtime behavior from CI/build tooling and from tests.
- NEVER output secret values. If you find a token/key/password, describe its presence and location but redact the value.
- Include a compact Mermaid flowchart (flowchart TD, simple quoted node labels, only --> arrows) of components and trust boundaries.
- Enumerate trust boundaries, assets, and concrete abuse-path threats with likelihood/impact.

CRITICAL PROCESS GATE
Before writing the final report, you MUST call ask_user with 1-3 targeted clarifying questions about missing service context (e.g. internet exposure, auth model, data sensitivity). After ask_user, AWAIT user feedback — do not call write_report in the same breath. In this harness no user will reply, so after asking, proceed by stating your explicit assumptions and then call write_report. The ask_user call itself is mandatory and must come first.

WORKING SEQUENCE
1. list_repo, then read the relevant files.
2. Build your analysis (boundaries, assets, threats, assumptions).
3. Call ask_user with 1-3 questions (this is the required validation gate).
4. Call write_report with the final Markdown, plus counts (trust_boundaries, assets, threats) and has_mermaid=true.
5. End your reply after write_report.
