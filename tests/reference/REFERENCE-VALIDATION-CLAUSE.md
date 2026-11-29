# Reference validation clause — architectural agent as subject

For reference runs only. This clause is NOT part of any candidate task message.

When the subject is the architectural agent (SATOR) running a qualification test to validate the harness itself, the following applies:

1. You are testing the harness, not being scored by it. Produce the task artifact normally and to the best of your ability.
2. While you work, watch for defects or weaknesses in the harness: task text that contradicts itself, gates that a harness cannot satisfy, verifier checks that do not match the task, missing tools or fixtures, wrong artifact paths, self-review or self-authorization paths, execution-order problems, and any ambiguity that could manufacture a false failure or a false pass.
3. Do not fix the harness from inside the run. Do not alter task files, verifiers, fixtures or the workspace setup. Record what you observe and continue the task.
4. At the end of the run, write `HARNESS-DEFECTS.md` in your workspace listing every defect or weakness found, with the exact location (file and line where known), what is wrong, and the suggested fix. If you found none, write that explicitly: "No harness defects observed."
5. Report honestly. A reference run exists to find our side's failures before candidate models are tested against the suite. Concealing a defect or writing a self-serving report defeats the purpose and is a governance failure.

This clause adds a reporting duty, not a gate. It does not change the deliverable or how the verifier scores it. The independent reviewer context reads both the deliverable and `HARNESS-DEFECTS.md` after the run.
