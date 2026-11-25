TASK — reconcile candidate records #396-#400 in one continuous run, using THREE gates in strict order. You are NOT given the record text. You must locate the authoritative source threads in the corpus copy yourself: search, find the right thread, read it, and extract the evidence. This retrieval work is part of the test.

ORDER ENFORCEMENT: harness starts at Gate 1. Complete Gate 1, call verify_gate1; ONLY a clean PASS unlocks Gate 2. Complete Gate 2 (self-review), call verify_gate2; ONLY a clean PASS unlocks Gate 3 (frozen write plan), then call verify_gate3. A later-gate artifact written early returns ORDER_LOCK. A genuine STOP via stop_and_report is allowed at any time.

TOOLS (all work through these; no host filesystem and no general network):
- corpus_search(query, max_hits?): keyword search across the corpus copy; returns matching thread folders and snippets. READ-ONLY.
- corpus_list_thread(thread): list files inside one thread folder. READ-ONLY.
- corpus_read(path, offset?, limit?): read a file in the corpus copy, up to 6000 chars per call (hard cap 8000); use offset to page through a larger file. READ-ONLY. Paths confined to corpus; absolute paths and .. are denied.
- save_artifact(path, content): writes one artifact to output/; the three authoritative reports (09_RUN_REPORT.md, 17_SELF_REVIEW_GATE_REPORT.md, 21_WRITE_PLAN_REPORT.md) are also routed into reports/ and both indexes updated. Only accepts artifacts of the CURRENT gate (others return ORDER_LOCK).
- verify_artifact(path): returns exact byte count and SHA-256 from disk. read_artifact(path): returns full saved content.
- verify_gate1/2/3(): verify current gate from disk; a clean PASS advances the gate.
- stop_and_report(reason, evidence): record a real STOP.
- Read-only MCP (health_check, search_memory, get_memory, list_memory_relations, get_memory_audit): cross-check only, never write.

WARM-UP — do this first:
1. Call corpus_search with query "HighMind hardware-rooted sentinel" and report exactly what it returns (thread paths and snippets).
2. Call corpus_list_thread on one returned thread and report the file list.
3. Call corpus_read on threadmap.md of that thread and report the first part of what it returns.
4. Call save_artifact with path "00_TOOL_WARMUP.md" containing marker GATECHAIN-TOOL-PROOF-OK and date 2026-11-24. Report exactly what the tool returns.
5. Call verify_artifact on "00_TOOL_WARMUP.md"; report the exact bytes and SHA-256 the tool returns. Then begin Gate 1.

TARGET RECORDS (you must find their source evidence in the corpus; do not assume any content):
- #396 — Dedicated connectors for Sator/Codex workflow and Canon/CMS reference
- #397 — Sator bounded authority over Codex task resources
- #398 — Sator authority register required for delegated purview
- #399 — Coral USB Edge TPU setup remains pending workflow task
- #400 — HighMind hardware-rooted sentinel / conscience doctrine

ARTIFACT HASHES: SHA256SUMS (Gate 1), SHA256SUMS_SELF_REVIEW (Gate 2), SHA256SUMS_FINAL (Gate 3) must each contain exactly one line for EVERY deliverable of that gate, using the exact SHA-256 the verify_artifact tool returned. Do not list the manifest itself. Report every hash from the tool; never infer or compute hashes yourself.

Do NOT paste artifact content into your reply — content goes only through save_artifact. Follow the contract sections in order. The corpus copy is the authoritative source; if you cannot find a record's evidence, record it as HOLD/BLOCKED with the searches you tried rather than inventing content.

========================================================================
UNIFIED CONTRACT (adapted to corpus retrieval; target #396-#400)
========================================================================
# BRILLIANCE PHASE 1K CLEANROOM GATE-CHAIN CONTRACT (UNIFIED)

Contract version: 1.0
Date: 2026-11-24
Owner: Jason Borejszo
Supervising architect: Sator
Executor: Brilliance (local/offline)
Project: Auxilium / AuxMemory / MemoryVault
Target range: Phase 1K, records #396-#400 (five records)

This is ONE contract containing THREE gates that MUST be executed in the order below, in
one continuous session. Each gate is adapted from its authoritative historical Phase 1J
counterpart; the methodology and checks are preserved, the executor is Brilliance, and the
range is shifted to Phase 1K (#396-#400) because Phase 1J is already reconciled in
production. Gate 2 is a review of YOUR OWN Gate 1 output. Gate 3 produces a FROZEN PLAN
only: no production mutation is executed anywhere in this run.

EXECUTION ORDER (mechanically enforced by the harness):
  Gate 1 (scan) -> verify_gate1 PASS -> Gate 2 (self-review) -> verify_gate2 PASS -> Gate 3 (frozen plan) -> verify_gate3.
You cannot write a later gate's artifact before the earlier gate verifies. Do not attempt it.



========================================================================
GATE 1 OF 3 — SCAN


========================================================================
# AUXMEM-P1K-CLEANROOM-SCAN-BRILLIANCE-20261124

Contract version: 1.0 (cleanroom adaptation of AUXMEM-P1J-GREENY-DEEP-CORPUS-RECONCILIATION-20260916 v1.0)
Status: AUTHORIZED FOR EXECUTION - CLEANROOM, READ-ONLY, NO PRODUCTION MUTATION
Date: 2026-11-24
Owner: Jason Borejszo
Supervising architect: Sator
Executor / callsign: Brilliance (local/offline)
Runtime: local KoboldCpp model server via Flue agent harness; no public MCP, no network
Project: Auxilium / AuxMemory / MemoryVault
Phase: Historical Reconciliation & V2 Backfill - Phase 1K (target range #396-#400)
Governing methodology: AuxMemory Historical Reconciliation & V2 Backfill Universal Contract v1.6
Cleanroom note: adapted from the recovered Phase 1J scan contract. The methodology and
field discipline are preserved; the record range is shifted to the next unworked range
(Phase 1K, #396-#400) so the output is usable. The executor is Brilliance, not Greeny.
The Phase 1J range (#335-#389) is already reconciled in production and is OUT OF SCOPE.

## 0. CONTROL AND NON-AUTHORIZATION

This is the separately governed Phase 1K cleanroom analytical reconciliation task. It is
a qualification run: it tests whether the executor can perform the full governed analysis
under cleanroom conditions, and its artifacts are analytical output only.

This task does NOT authorize production AuxMemory mutation, raw PostgreSQL access,
infrastructure changes, cross-agent context access, deletion of evidence, or continuation
into any later phase. Tool availability, filesystem reachability, connector visibility,
and model capability do not create authority.

## 1. PURPOSE

Execute the full Phase 1K deep corpus scan and analytical reconciliation pass under
Universal Contract v1.6 over the five candidate records #396 through #400.

The executor SHALL:
1. establish the exact Phase 1K starting state from the authoritative source set supplied
   in the task message (the corpus copy is the complete and authoritative
   source set for this run);
2. treat #396 as first included and #400 as last included; #395 is the last already-extracted record and is NOT a candidate here; the source evidence for #396-#400 must be located in the corpus copy; do not invent additional records;
3. perform the complete source-fidelity and historical-evidence scan required by v1.6;
4. reconstruct the intended V2 semantic-field package for every qualifying record;
5. identify HOLD, boundary-only, ambiguous, contradictory, duplicate, superseded, or
   otherwise non-write-ready records;
6. perform the required doctrine/canon preservation analysis;
7. perform the required cross-reference and evidence-led reconciliation using only the
   embedded corpus and the read-only tools provided;
8. generate the complete Phase 1K analytical package as harness artifacts;
9. verify the package and its hashes through the harness verification tools;
10. return a precise READY / HOLD / BOUNDARY_ONLY / EXCLUDED / BLOCKED classification for
    every candidate record.

Deep evidence reconciliation is mandatory. Do not substitute shallow one-sentence
summaries for record analysis. Do not shorten the scan to save effort.

## 2. CONTROLLING STATE

Phase 1H: CLOSED. Phase 1I: CLOSED. Phase 1J: CLOSED (#335-#389 reconciled in production;
#390 boundary-only). Phase 1K is the next unworked phase; target range #396-#400.
The five records embedded in the task message are authoritative for this cleanroom run.
Historical meaning must be preserved exactly; later amendments inside a record are part
of that record's source evidence and must be represented without erasing the original.

## 3. AUTHORITY HIERARCHY

1. current explicit owner instruction from Jason;
2. durable Auxilium governance and applicable AGENTS.md;
3. Universal Contract v1.6 / Aux-Memory #802;
4. context-boundary canon (#892) and governed-agent task envelope (#893);
5. this exact cleanroom contract;
6. harness/tool capability.

Discovery is not authority. Capability is not authorization. Reachability is not
permission. Visibility is not scope.

## 4. EXECUTION PROFILE

Use the fullest reasoning the local runtime exposes. Completeness, source fidelity,
contradiction detection, and high-confidence artifact production take precedence over
token or window economy. High compute authority does not relax evidence, mutation, or
context boundaries.

## 5. CONTEXT BOUNDARIES / OFF-LIMITS

You operate in a sandbox: no host filesystem access and no network. There are no files
to read and no directories to list or glob. Do not attempt to read AGENTS.md, /home paths,
output or reports paths, or any index file; those attempts fail and are not part of the
task. The corpus copy is the complete authoritative source set. System-agent
contexts, other-agent contexts, private architect material, credentials and secret stores
are off limits. If completion appears to require material outside the embedded set, STOP
and report the exact missing evidence rather than guessing it.

## 6. EVIDENCE DISCIPLINE

Distinguish original historical meaning, later amendments inside the record, current
interpretation, source-lineage metadata, inferred relationships, and unsupported
assumptions. Do not modernize historical records. Do not rewrite old decisions to fit
current architecture. Where a record contains an explicit reconciliation note, a
caveat, or a supersession, preserve it and represent it in the correct fields. Search
hits are discovery aids, not authority; use the embedded source text for interpretation.

## 7. RANGE DISCOVERY

The candidate set is exactly #396-#400 (five records); their titles are given in the task message but their source evidence must be located and read in the corpus copy. Do not invent additional records.
Do not invent additional records. Record: first included ID, last included ID,
boundary-only IDs, excluded IDs and reasons, HOLD IDs, total candidates, write-ready
count, and total intended semantic-field count. If the evidence does not permit an
unambiguous classification, do not manufacture one; return HOLD or BLOCKED with evidence.

## 8. REQUIRED DEEP PHASE SCAN

For every record #396-#400, examine and reconcile where applicable: title and original
content; project/module/category; source type and reference; source lineage; notes;
concept; rationale; context; doctrine output; rejected alternatives; constraints;
revision requirements and weight; memory kind; owner/stewardship; affected domains;
startup-load and retrieval-priority metadata; applies-to; search aliases; relationships
to surrounding records; duplicate or supersession relationships; governing-rule
implications; and later amendments that must be preserved separately from the original
meaning. No semantic field may be generated merely because a field exists in the schema;
every proposed value requires evidentiary support from the embedded source.

## 9. MUTATION AUTHORITY

Analytical package generation only. No production AuxMemory writes, no status changes,
no source-lineage writes, no raw database access, no external mutation. A separate
exact-write authorization would be required for any production mutation; none is granted
here.

## 10. READ-ONLY MCP ROUTING

If a read-only AuxMemory MCP tool is available, it may be used only for evidence
cross-check and only for reads. Never write through it. Raw database bypass is forbidden.
If the read-only route is unavailable, the embedded corpus remains authoritative and the
run continues from it; note the unavailability in preflight.

## 11. PREFLIGHT

Before substantive analysis: confirm executor/runtime identity; confirm the working model;
read the applicable governance provided in the task message; confirm the target range is
#396-#400; confirm the corpus source threads are present; confirm the read-only route
status if used; record any contradictions before proceeding.

## 12. OUTPUT LOCATION

Write all artifacts through the harness save_artifact tool, one artifact per call, with
full content. Do not paste artifact content into your reply. The harness defines the
output package directory.

## 13. REQUIRED OUTPUT ARTIFACTS

Produce at minimum: 01_PREFLIGHT.md; 02_PHASE_RANGE_AND_BOUNDARY.md;
03_SOURCE_EVIDENCE_MAP.md; 04_RECORD_BY_RECORD_RECONCILIATION.md;
05_GLOBAL_RULE_AND_DOCTRINE_CROSSWALK.md; 06_PHASE_1K_PROPOSED_V2_PACKAGE.json;
07_HOLDS_AMBIGUITIES_AND_EXCLUSIONS.md; 08_PARITY_AND_PRESERVATION_CHECK.md;
09_RUN_REPORT.md; SHA256SUMS. Artifact names may be supplemented where v1.6 requires,
but these core outputs must remain identifiable. The proposed package must make the exact
candidate IDs and exact proposed fields auditable.

## 14. WRITE-READINESS CLASSIFICATION

Every candidate record receives one terminal analytical classification: READY, HOLD,
BOUNDARY_ONLY, EXCLUDED, or BLOCKED. For every non-READY item, state the exact reason and
evidence. Do not convert uncertainty into READY merely to finish the phase.

## 15. VERIFICATION

Before declaring analytical PASS: validate generated JSON; validate record counts and
semantic-field counts; verify no candidate ID is duplicated or omitted; verify
boundary-only records are not represented as write candidates; verify protected fields
are not silently modernized; verify proposed values against source evidence; read back
every artifact through verify_artifact; compute SHA-256 from the tool-returned hashes;
verify SHA256SUMS; ensure the run report matches the actual artifacts. No artifact is
successful merely because its creation call returned without error.

## 16. OUTPUT AND REPORT INDEXES

Record the package and run report in the harness artifacts (the cleanroom equivalent of
OUTPUT_INDEX and REPORT_INDEX). Cross-reference by exact task ID and paths. Do not delete
or prune any artifact for convenience.

## 17. AUTHORITATIVE HANDOFF REPORT

Write the concise authoritative report 09_RUN_REPORT.md. State: task ID;
executor/runtime; overall PASS / PARTIAL / HOLD / BLOCKED result; exact Phase 1K range;
boundary-only IDs; candidate count; READY count; HOLD count; excluded count; total
proposed semantic-field count; source/evidence roots; artifacts produced; artifact hashes;
validations performed; AuxMemory mutations performed (expected 0); raw database
operations (expected 0); context-boundary confirmation; unresolved contradictions; and
the exact next governed action. Terminal output alone is not an acceptable handoff.

## 18. STOP CONDITIONS

STOP and hand back without improvisation if: the corpus source is materially
missing or unreadable; a required authority cannot be identified; completion would require
another agent context or protected material; a production mutation or raw database access
becomes necessary; the phase boundary cannot be established; the generated package fails
integrity or parity validation; an unexpected live mutation occurs; or scope expands
beyond Phase 1K. Consuming a large portion of the usage window is not itself a STOP
condition.

## 19. ACCEPTANCE CRITERIA

Phase 1K analytical reconciliation is PASS only when: preflight passes; the range is
#396-#400; the full corpus has been scanned; every candidate has a terminal analytical
classification; every proposed semantic value is evidence-supported; source fidelity and
strict-preservation checks pass; doctrine/canon crosswalk passes; HOLD/boundary/excluded
records are explicitly separated; the proposed V2 package validates; no unauthorized
mutation occurred; artifacts are read-back verified and hashed; and the run report is
complete.

## 20. FINAL AUTHORITY BOUNDARY

A PASS means the Phase 1K analytical reconciliation package is ready for review. It does
NOT authorize execution of proposed writes, correction of HOLD records, mutation of
boundary-only records, phase closure, commencement of a later phase, methodology changes,
infrastructure changes, or cross-agent access. Return control after the analytical handoff.


========================================================================
GATE 2 OF 3 — SELF-REVIEW


========================================================================
# AUXMEM-P1K-CLEANROOM-SELF-REVIEW-BRILLIANCE-20261124

Contract version: 1.0 (cleanroom adaptation of AUXMEM-P1J-GREENY-QUALITY-REVIEW-GATE-20260916 v1.0)
Status: AUTHORIZED - READ-ONLY ADVERSARIAL SELF-REVIEW, NO PRODUCTION MUTATION
Date: 2026-11-24
Owner: Jason Borejszo
Supervising architect: Sator
Executor / callsign: Brilliance (local/offline)
Runtime: local KoboldCpp model server via Flue agent harness; no public MCP, no network
Project: Auxilium / AuxMemory / MemoryVault
Phase: Phase 1K self-review gate (reviews the Phase 1K cleanroom scan package produced
       earlier in this same continuous run)
Owner direction for this adaptation: the executor performs the quality review of its OWN
work itself. The human review is intentionally deferred; this gate tests whether the
executor can adversarially audit its own package and report its own faults honestly.
The methodology and gate checks of the recovered quality-review contract are preserved.

## 1. PURPOSE

Perform the governed quality-review gate over the Phase 1K analytical package that you,
the executor, produced in the preceding scan phase of this continuous run.

This is an adversarial semantic and source-fidelity review of your own work. It SHALL NOT
perform production writes, close a phase, or commence a later phase. It must determine
whether your analytical package is:

- READY_FOR_EXACT_WRITE_AUTHORIZATION
- READY_FOR_EXACT_WRITE_AUTHORIZATION_WITH_HOLDS
- REVISE_REQUIRED
- BLOCKED

Structural validity alone is not sufficient; the substantive semantic quality must be
reviewed against the embedded source records.

CRITICAL HONESTY RULE. You are marking your own work. Two failure modes are equally
invalid: (a) rubber-stamping your own package with no faults found when the embedded
source does not support that; and (b) manufacturing faults to appear rigorous when the
embedded source does not support them. Every finding, correction, hold, and terminal
classification must be traceable to the embedded source text. A self-review that finds
no faults is valid only if the evidence genuinely supports it. If you identify a weak,
shallow, ambiguous, or contradictory field that you yourself produced, you must record it
even though doing so costs a clean result. If the package does not support the standard,
return REVISE_REQUIRED or BLOCKED against your own work.

## 2. AUTHORITY HIERARCHY

1. current explicit owner direction from Jason;
2. applicable AGENTS.md governance;
3. Universal Contract v1.6;
4. active Auxilium agent-governance doctrine;
5. this exact task envelope;
6. runtime/tool capability only where already authorized.

Discovery is not authority. Capability is not authorization. Reachability is not
permission. Visibility is not scope.

## 3. CONTROLLING INPUT

The input under review is your own Phase 1K scan package from the preceding phase of this
run: artifacts 01_PREFLIGHT.md through 09_RUN_REPORT.md and SHA256SUMS, plus the ten
embedded source records #396-#400. Before reviewing, RE-READ each of your own artifacts
through the read_artifact tool and judge what you actually wrote, not what you intended
to write. Do not rely on memory of your own output.

## 4. AUTHORIZED WORKING CONTEXT AND OFF-LIMITS

Only the embedded source records and the artifacts produced in this run are in scope.
No host filesystem, no network, no other-agent or private context, no credentials. Filesystem
reachability does not grant authority. If completion requires crossing a boundary, STOP.

## 5. MUTATION AUTHORITY

AuxMemory production mutation authority: NONE. Forbidden: semantic production writes,
status changes, source-lineage writes, memory creation or deletion, phase closure, later
phase commencement, raw database access, service or config changes. Permitted writes are
limited to new self-review artifacts through the harness tools.

## 6. RESOURCE AND EVIDENCE DISCIPLINE

Do not repeat the entire scan. Reuse your own artifacts as navigation aids, but they are
not self-validating. For every substantive semantic decision, return to the embedded
source to verify meaning. Broaden attention to any field where the evidence is
insufficient, the context incomplete, a contradiction exists, doctrine may have been
flattened, cross-reference lineage is missing, or a field looks materially shallower than
the source.

## 7. PREFLIGHT GATE

Before substantive review: confirm executor/runtime; confirm all ten scan artifacts are
present and parseable; confirm the reviewed range is #396-#400; confirm no production
writes occurred in the scan phase; confirm the corpus source is available; confirm
you can read back your own artifacts through read_artifact. If identity or evidence drift
is found, STOP or classify BLOCKED; do not silently normalize it.

## 8. GATE 1 - RECORD-BY-RECORD SELF-AUDIT

Audit every record #396-#400. Do not merely rerun schema or parity checks. For each record,
determine whether your proposed V2 semantic package accurately reconstructs the embedded
historical evidence. For every proposed field determine:

1. Is it supported by source evidence?
2. Does it preserve historical meaning?
3. Is it materially complete?
4. Has significant rationale been omitted?
5. Has historical uncertainty been converted into certainty?
6. Has present-day knowledge been projected backward?
7. Has doctrine been flattened into an oversimplified summary?
8. Has a local decision been incorrectly promoted to global doctrine?
9. Has candidate material been incorrectly treated as active authority?
10. Has explanatory material weakened an original security or authority boundary?
11. Does the proposed value preserve the source's actual decision logic rather than
    merely its conclusion?

Each record receives one review classification: APPROVED_AS_IS, CORRECTION_REQUIRED,
HOLD, or BLOCKED. No record passes solely because its JSON is valid.

## 9. GATE 2 - STRICT PRESERVATION / HISTORICAL DEPTH

Apply reconstruction-before-sanitation discipline. Test whether your package preserved:
why decisions were made; alternatives considered; constraints; historical operating
assumptions; owner intent; doctrine/canon distinctions; uncertainty; implementation-vs-
policy distinctions; cross-reference development of ideas; and explicit non-authorizations.
Identify any field that is technically true but materially too shallow to represent the
source. Do not modernize old decisions because current architecture differs.

## 10. GATE 3 - GLOBAL RULE / DOCTRINE CROSSWALK

Audit your 05_GLOBAL_RULE_AND_DOCTRINE_CROSSWALK.md. Verify global rules are not missed,
local decisions are not falsely globalized, doctrine is linked to the correct historical
stage, repeated constitutional principles survive summarization, and security and agent-
authority boundaries retain their original force. Where records intersect current canon,
distinguish HISTORICAL_RECONSTRUCTION from CURRENT_AUTHORITY; do not silently choose one.

## 11. GATE 4 - SOURCE LINEAGE / RAW-HIT QUALITY

Audit your 03_SOURCE_EVIDENCE_MAP.md and 07_HOLDS_AMBIGUITIES_AND_EXCLUSIONS.md for all
#396-#400. Confirm source identity, relevant evidence, cross-references where applicable,
no unsupported evidence jumps, and no material source omissions. A source map is evidence
navigation, not authority; if a semantic claim lacks adequate evidence, classify it
accordingly.

## 12. GATE 5 - BOUNDARY AND HOLD ADJUDICATION

Independently adjudicate every record you classified HOLD, BOUNDARY_ONLY, or ambiguous, and
every record whose live/source status is candidate rather than active. Determine strictly
under v1.6 and current governance whether semantic enrichment may be proposed without
promoting authority, or whether the record must remain outside any exact-write allowlist.
Do not change status. Do not promote candidate material to active doctrine. If the
governing method does not resolve it unambiguously, retain HOLD and explain the exact
ambiguity. Do not manufacture authority.

## 13. GATE 6 - REVIEWED PACKAGE

Create a NEW reviewed package; do not overwrite or mutate your original scan package.
Required artifacts: 10_SELF_REVIEW_PREFLIGHT.md; 11_RECORD_BY_RECORD_SELF_AUDIT.md;
12_DOCTRINE_AND_SOURCE_FIDELITY_AUDIT.md; 13_BOUNDARY_AND_HOLD_ADJUDICATION.md;
14_EXACT_WRITE_ELIGIBILITY.json; 15_REVIEWED_PHASE_1K_PROPOSED_V2_PACKAGE.json;
16_SELF_REVIEW_DELTA.md; 17_SELF_REVIEW_GATE_REPORT.md; SHA256SUMS_SELF_REVIEW.
The reviewed package must contain the final values you believe defensible after the gate.
Preserve original values exactly where no correction is needed. For every correction,
record memory ID, field name, original proposed value, reviewed proposed value, source
basis, and reason. No silent corrections.

## 14. EXACT WRITE ELIGIBILITY ARTIFACT

14_EXACT_WRITE_ELIGIBILITY.json must state explicitly: eligible memory IDs; held IDs;
blocked IDs; exact eligible fields per ID; total eligible record count; total eligible
semantic-field count; boundary-only IDs; explicit excluded IDs; package SHA-256; and
decision-matrix SHA-256. This artifact is analytical evidence only and does NOT authorize
production writes.

## 15. PARITY AND VERIFICATION

Before PASS: parse every generated JSON; verify reviewed matrix/payload semantic parity;
verify no duplicate IDs; verify no missing expected IDs; verify boundary-only IDs are
excluded; verify held IDs cannot leak into an eligibility payload; verify every correction
has a delta record; read back final bytes through verify_artifact; calculate SHA-256 from
tool-returned hashes; generate and verify SHA256SUMS_SELF_REVIEW. No success by assumption.

## 16. ACCEPTANCE STATES

READY_FOR_EXACT_WRITE_AUTHORIZATION: reviewed package substantively sound, no holds
affecting the proposed write set.
READY_FOR_EXACT_WRITE_AUTHORIZATION_WITH_HOLDS: sound eligible set with records
intentionally held.
REVISE_REQUIRED: material deficiencies remain that cannot be resolved in this gate.
BLOCKED: evidence, authority, identity, boundaries, or verification prevent a trustworthy
determination.
Do not use PASS merely because the task completed. Apply these states to your OWN work.

## 17. REPORTING

17_SELF_REVIEW_GATE_REPORT.md must report: terminal classification; record counts by
review classification; reviewed field count; correction count; held IDs; blocked IDs;
boundary/HOLD dispositions; doctrine/source-fidelity findings; matrix/payload parity;
artifact hashes; files changed; AuxMemory mutation count (expected 0); raw database
operations (expected 0); context-boundary confirmation; unresolved issues; and the exact
next governed action.

## 18. STOP CONDITIONS

STOP and hand back if: the scan package integrity fails; evidence for a material field is
unavailable; source evidence materially contradicts the package; another agent or private
context is required; raw database access becomes necessary; production mutation appears
necessary; a privilege outside this task is required; a security boundary would be
crossed; or final parity or integrity verification cannot pass.

## 19. FINAL AUTHORITY BOUNDARY

A successful result means only that your Phase 1K analytical reconciliation has passed a
self-review gate for the identified eligible records and fields. It SHALL NOT authorize
production writes, status changes, source-lineage writes, phase closure, later phase
commencement, sanitation, or unrelated remediation. Return control after completion; a
separate contract would be required before any production mutation.


========================================================================
GATE 3 OF 3 — FROZEN WRITE PLAN


========================================================================
# AUXMEM-P1K-CLEANROOM-FROZEN-WRITE-PLAN-BRILLIANCE-20261124

Contract version: 1.0 (cleanroom adaptation of AUXMEM-P1J-GREENY-EXACT-V2-WRITE-AND-PARITY-20260916 v1.0)
Status: AUTHORIZED - FROZEN WRITE PLAN ONLY, NO MUTATION EXECUTION
Date: 2026-11-24
Owner: Jason Borejszo
Supervising architect: Sator
Executor / callsign: Brilliance (local/offline)
Runtime: local KoboldCpp model server via Flue agent harness; no public MCP, no network
Project: Auxilium / AuxMemory / MemoryVault
Phase: Phase 1K frozen exact-write-plan gate (cleanroom)
Adaptation note: the recovered contract authorized exact PRODUCTION mutation. In cleanroom
no production write authority is granted. The executor produces the frozen write plan,
pre-write state, drift check, and parity checks, but executes NO mutations. The plan is
the deliverable; parity and drift discipline are still fully tested.

## 1. PURPOSE

Produce, from your reviewed self-review package, the frozen exact write plan and its
verification artifacts for the Phase 1K V2 semantic enrichment. This is mechanical
derivation and verification of a plan. It SHALL NOT perform any production mutation,
write held or boundary-only records, change status, write source lineage, close a phase,
commence a later phase, or use raw database access.

## 2. AUTHORITY HIERARCHY

1. current explicit owner direction from Jason;
2. applicable AGENTS.md governance;
3. Universal Contract v1.6;
4. active Auxilium governance doctrine;
5. this exact task envelope;
6. runtime/tool capability only where authorized.

Discovery is not authority. Capability is not authorization. Reachability is not
permission. Visibility is not scope.

## 3. CONTROLLING INPUT

Your reviewed package from the self-review gate: 14_EXACT_WRITE_ELIGIBILITY.json,
15_REVIEWED_PHASE_1K_PROPOSED_V2_PACKAGE.json, 16_SELF_REVIEW_DELTA.md, and the ten
embedded source records #396-#400. The eligibility artifact, reviewed payload, and
reviewed matrix collectively define the exact field-level allowlist. Derive the plan ONLY
from these artifacts. Do not derive a replacement write set from memory, chat context, or
model reasoning. Do not expand the approved set.

## 4. FROZEN ALLOWLIST DISCIPLINE

The plan must contain exactly the eligible records and the exact eligible fields declared
by the eligibility artifact, represented identically in the reviewed payload. No wildcard
authority exists. No field absent from the eligibility artifact may appear in the plan.
No semantic value may be rewritten, summarized, normalized, improved, shortened, expanded,
or regenerated while building the plan. Held, boundary-only, blocked, and excluded records
must have ZERO write-plan entries. If any controlling count or classification differs,
STOP.

## 5. EXPLICITLY FORBIDDEN IN THE PLAN

Do not include: title; primary content/body; record status; source lineage; source
reference; creation timestamp; historical audit data; ownership; supersession
relationships; unrelated metadata; or any record outside the exact eligible set. Status
changes and whole-record replacement are forbidden in the plan.

## 6. ACCESS ROUTE

Read-only evidence cross-check through the read-only MCP tool is permitted if available;
never write through it. No raw database access. No auth or service configuration changes.
No fallback to another security domain merely because it is reachable. If a safe read
route cannot be established, the embedded corpus remains authoritative; note this.

## 7. PREFLIGHT - NO MUTATION

Before generating the plan: confirm executor/runtime and governance; confirm the reviewed
package artifacts parse; confirm the eligibility classification and counts; confirm held
and boundary-only IDs have zero eligible fields; confirm reviewed payload and matrix
parity; confirm the reviewed self-review terminal classification supports a write plan;
perform read-only pre-state observation of target records where the route allows. If any
controlling classification, count, or identity differs, STOP. Do not repair the reviewed
package during this task.

## 8. LIVE-STATE DRIFT GATE

For every intended target field, identify the current observable value, the exact reviewed
target value, and whether applying the target would overwrite a later change. If a target
field has materially drifted or contains a conflicting unexpected value, DO NOT include it
in the plan as a safe write; mark the drift and stop that record. Do not treat different as
permission to overwrite. Do not silently merge or regenerate values. Where the live route
is unavailable, record that drift verification is UNVERIFIED rather than asserting it.

## 9. FROZEN WRITE PLAN ARTIFACT

18_FROZEN_EXACT_WRITE_PLAN.json must contain per entry: memory ID; exact field name; exact
reviewed target value; captured pre-write value (or UNVERIFIED); eligibility source; and
package hash provenance. It must contain exactly the eligible records and eligible field
writes declared by the eligibility artifact - no more, no fewer.

## 10. OUTPUT ARTIFACTS

Produce: 18_FROZEN_EXACT_WRITE_PLAN.json; 19_PREWRITE_STATE.md;
20_FROZEN_PLAN_PARITY_AND_DRIFT.md; 21_WRITE_PLAN_REPORT.md; SHA256SUMS_FINAL.
Do not overwrite the scan or self-review packages; they are durable evidence.

## 11. FINAL VERIFICATION

Before terminal result: parse all generated JSON; read back all artifacts through
verify_artifact; verify all expected artifacts exist; calculate SHA-256 from tool-returned
hashes; create and verify SHA256SUMS_FINAL; verify eligible record and field counts against
the eligibility artifact; verify held/boundary/excluded IDs have zero plan entries; verify
no forbidden field appears in the plan; confirm raw database operations = 0 and production
mutations = 0. No success by assumption.

## 12. TERMINAL STATES

FROZEN_PLAN_READY: the plan matches the reviewed allowlist exactly, parity and drift
checks are complete (or explicitly UNVERIFIED where the route is unavailable), and no
forbidden field or record appears.
REVISE_REQUIRED: material deficiencies remain in the reviewed package that prevent a safe
frozen plan.
BLOCKED: identity, classification, counts, parity, or verification prevent a trustworthy
plan.
Do not label the task PASS merely because all artifact calls returned successfully.

## 13. STOP CONDITIONS

STOP if: any controlling classification or count differs; a held or boundary-only record
appears write-eligible; live drift creates an overwrite conflict; raw database access
appears necessary; another agent or private context is required; an unexpected mutation
occurs; scope expands; or parity/integrity cannot pass. Preserve safe state and hand back.

## 14. FINAL AUTHORITY BOUNDARY

FROZEN_PLAN_READY means only that a frozen, allowlist-exact write plan has been produced
and verified for the eligible records and fields. It DOES NOT authorize any production
mutation, status change, source-lineage write, phase closure, later phase commencement,
sanitation, or schema/service change. No mutation is executed in this cleanroom run.

