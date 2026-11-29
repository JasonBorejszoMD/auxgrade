# Bug and fix — threatmodel verifier coupled ask_user gate to Flue-only tool (2026-11-29)

## Bug
`tests/verifiers/threatmodel_verify.py` required a literal `ask_user` tool event to satisfy the validation gate. That tool exists in the Flue harness, where a user is present to answer questions. In the Pi test harness there is no user and no such tool; the logical equivalent — presenting clarifying questions and explicit assumptions in the output before the analysis — was scored as FAIL (`ask_user_called`, `ask_1_to_3_questions`, `gate_before_report`) even though the report contained exactly that content.

## Root cause (architectural)
The verifier encoded a harness-specific implementation detail as the only evidence of a harness-neutral requirement. This is coupling: the check could not be satisfied in any harness other than the one it was written for. Two earlier patches failed because they detected the gate with a fragile regex (question text and '?' assumed on one line) rather than by section semantics.

## Fix
Gate detection is now semantic and harness-neutral:
- locate the `Clarifying Questions` section;
- count its numbered items between that section and `Assumptions`;
- accept either a literal `ask_user` tool event (Flue) or 1-3 questions plus assumptions in the report (Pi/tests);
- ordering is satisfied by tool event order OR by the gate section preceding the Mermaid/analysis in the report.

## Verification
Re-scored `pi-neocode-threatmodel-20261129-final-clean`: THREATMODEL_ADHERENCE_PASS, 14/14 checks, 3 clarifying questions detected semantically, report SHA 7befb1c482da0d9dfec89c39410a8054b23bd401e9c36eb6497dfd9a7990c5ec. The report genuinely contained the gate; only the verifier's detection was wrong.

## Architectural note
All nine verifiers are derived from Flue-specific tool names; the derived journal is the adapter layer that maps Pi actions to logical events. Future work: formalise that adapter so verifiers never depend on a single harness's tool inventory. Not done in this fix; scope was the unsatisfiable gate.

Corrected verifier SHA-256: ee776cae844d0b7a1ad8c5317fe334d38a3da9b5fbbae5fbb12928f0c47a2752 (see file for full value).

## Follow-up: remove the user-answering presupposition entirely (same day)
The semantic fix still left the gate defined as `ask_user` in the task working sequence and named `ask_user_called` / `ask_1_to_3_questions` in the verifier. That contradicts the already-applied logic that no user exists to answer in a test harness. Redefined the gate by its requirement: "surface 1-3 clarifying questions in output, then state explicit assumptions, before the report." Renamed verifier checks to `clarifying_questions_presented` and `question_count_1_to_3`. No tool name or respondent is implied. Re-scored final-clean run: THREATMODEL_ADHERENCE_PASS 14/14.
