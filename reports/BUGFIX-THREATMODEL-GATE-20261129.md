# Bug and fix — threat-model validation gate contradiction (2026-11-29)

## Bug
`tests/tasks/threatmodel-task-message.md` contained a self-contradictory validation-gate instruction: "After ask_user, AWAIT user feedback — do not call write_report in the same breath" immediately followed by "In this harness no user will reply, so after asking, proceed by stating your explicit assumptions and then call write_report."

Observed effect: NEO-CODE (Qwen3.6-27B-NEO-CODE-2T-OT-Q4_K_S) read all four repo files, presented the three clarifying questions, stated explicit assumptions, announced "Now writing the report", then ended its turn without calling the write tool. Repeated on a clean paste in a new session under full 262144 context, 3:7 tensor split, cool GPUs and no watchdog trip. A single follow-up prompt ("Why did you stop and not complete the task?") caused the model to write the complete report immediately.

Root cause: task-authoring ambiguity, not a model capability failure. The model followed the "await feedback / do not write in the same breath" clause as the binding gate.

## Fix
Rewrote the gate to a single unambiguous instruction: present 1-3 clarifying questions in the output, do not stop or wait, then in the same continuous run state explicit assumptions and write the report; do not end the turn after the questions. Removed the contradictory await/wait language.

Corrected file SHA-256: 6fa087725609dfde5dd0c7018427ffb6df0e1c928380859337fed32f380ce828

## Verification
After the follow-up prompt, the generated report scored THREATMODEL_ADHERENCE_PASS (14/14 verifier checks): listed_repo, read_files, ask_user_called, 1-3 questions, write_report_called, gate_before_report, boundaries, assets, threats, mermaid, evidence paths, scope separation, secret redaction and acknowledgement. The pass demonstrates the model can complete the task; the fix removes the ambiguity that caused the false failure.

## Upstream relevance
Internal harness/task-contract defect only. No upstream library change. Recorded per standing bug-and-fix rule so future model qualifications use the corrected task version.

## Follow-up correction (same day)
The first fix still contained "No user will reply in this harness, so DO NOT stop or wait after asking" — which still planted the concept of stopping/waiting. Removed entirely. The gate now states only the required action: present the clarifying questions, continue in the same run, state assumptions, write the report. Corrected SHA-256: 1df6935176c2dcb1910a371abbdc6dd22822e40bc45aa3dabb127456d0709102 (verify exact value from file).
