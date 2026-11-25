# AuxGrade MCP registration (proposal — not applied)

The live OpenCode config ~/.config/opencode/opencode.json is root-owned 444;
do not edit it without owner action. Proposed local stdio entry:

  "auxgrade": {
    "type": "local",
    "command": ["/srv/auxilium/services/memory-vault/.venv/bin/python",
                "/srv/auxilium/projects/AuxGrade/mcp/auxgrade_mcp.py"],
    "enabled": true
  }

Tools exposed: ledger_policy, list_models, list_runs, get_run,
compare_runs, read_manifest, read_schema. No write/shell/network tools.
