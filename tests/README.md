# Qualification test suite

The exact tests that produced the run records in `runs/`. Versioned so a verdict
can always be re-run against the code that produced it, and so profiles can be
improved from what actually discriminated between models.

- `agents/` — the nine Flue harnesses (one per profile).
- `verifiers/` — the nine Python verifiers that judge the artifacts.
- `tasks/` — the neutral task messages fed to each harness.
- `reference/` — reference assets used by the verifiers.

Profiles: tdd, debug, citations, actionitems, threatmodel, handoff,
marketingplan, planning, securityhardening.

Run a harness from the .flue-stage1 working directory with Node 24:
  export PATH=/home/growstore/.nvm/versions/node/v24.15.0/bin:$PATH
  <PROFILE>_MODEL_ID=<id> <PROFILE>_BASE_URL=http://127.0.0.1:5001/v1 \
    ./node_modules/.bin/flue run <agent.ts> --message "$(cat <task.md>)"
  python3 <verifier.py> <artifact-dir>

No secrets, no model weights, no corpus text — harness code, verifiers and tasks only.
