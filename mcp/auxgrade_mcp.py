"""AuxGrade MCP - scoped READ-ONLY access to the model qualification ledger.

Built with FastMCP (mcp.server.fastmcp), the same SDK family as the
MemoryVault read-only MCP and AuxTask SDK 2.2.0.

No write tools. No shell. No network. All paths confined to the ledger root.
Every query is appended to query_ledger.jsonl.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

LEDGER_ROOT = Path("/srv/auxilium/projects/AuxGrade").resolve()
RUNS = LEDGER_ROOT / "runs"
CONTRACTS = LEDGER_ROOT / "contracts"
QUERY_LEDGER = LEDGER_ROOT / "query_ledger.jsonl"

mcp = FastMCP(
    "AuxGrade Qualification Ledger (Read Only)",
    instructions=(
        "Scoped read-only access to model qualification records. No writes, no "
        "shell, no network. Paths are confined to the ledger root. Records are "
        "append-only; a re-test is a new run_id, never an edit."
    ),
)


def _log(query: str, detail: str = "") -> None:
    entry = {"query": query, "detail": detail[:200]}
    with QUERY_LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _safe(p: Path) -> Path | None:
    try:
        r = p.resolve()
    except Exception:
        return None
    if r == LEDGER_ROOT or LEDGER_ROOT in r.parents:
        return r
    return None


@mcp.tool()
def ledger_policy() -> dict[str, Any]:
    """Return the fixed read-only ledger policy."""
    _log("ledger_policy")
    return {
        "ok": True,
        "profile": "read_only",
        "root": str(LEDGER_ROOT),
        "write_tools": False,
        "shell": False,
        "network": False,
        "append_only": True,
    }


@mcp.tool()
def list_models() -> dict[str, Any]:
    """List model folders in the ledger."""
    _log("list_models")
    models = sorted(p.name for p in RUNS.iterdir() if p.is_dir())
    return {"models": models, "count": len(models)}


@mcp.tool()
def list_runs(model: str) -> dict[str, Any]:
    """List run IDs recorded for one model."""
    _log("list_runs", model)
    d = _safe(RUNS / model)
    if d is None or not d.is_dir():
        return {"error": "MODEL_NOT_FOUND"}
    runs = sorted(p.stem for p in d.glob("*.json"))
    return {"model": model, "runs": runs, "count": len(runs)}


@mcp.tool()
def get_run(model: str, run_id: str) -> dict[str, Any]:
    """Get one full qualification run record by model and run ID."""
    _log("get_run", f"{model}/{run_id}")
    if "/" in run_id or ".." in run_id or "\\" in run_id:
        return {"error": "INVALID_RUN_ID"}
    p = _safe(RUNS / model / f"{run_id}.json")
    if p is None or not p.is_file():
        return {"error": "RUN_NOT_FOUND"}
    return json.loads(p.read_text(encoding="utf-8"))


@mcp.tool()
def compare_runs(model: str, run_a: str, run_b: str) -> dict[str, Any]:
    """Compare two run records for one model on key fields."""
    _log("compare_runs", f"{model}/{run_a}/{run_b}")
    fields = ("verdict", "attribution", "gates_reached", "artifacts",
              "model_attributable", "model_findings", "independent_verification")
    out: dict[str, Any] = {}
    for rid in (run_a, run_b):
        if "/" in rid or ".." in rid or "\\" in rid:
            return {"error": "INVALID_RUN_ID"}
        p = _safe(RUNS / model / f"{rid}.json")
        if p is None or not p.is_file():
            return {"error": "RUN_NOT_FOUND", "run_id": rid}
        d = json.loads(p.read_text(encoding="utf-8"))
        out[rid] = {k: d.get(k) for k in fields}
    return {"model": model, "runs": out}


@mcp.tool()
def read_manifest() -> dict[str, Any]:
    """Return the SHA256SUMS manifest entries."""
    _log("read_manifest")
    p = _safe(LEDGER_ROOT / "SHA256SUMS")
    if p is None or not p.is_file():
        return {"error": "MANIFEST_NOT_FOUND"}
    lines = [x for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    return {"entries": len(lines), "lines": lines}


@mcp.tool()
def read_schema() -> str:
    """Return the ledger README describing the append-only schema."""
    _log("read_schema")
    p = _safe(LEDGER_ROOT / "README.md")
    if p is None or not p.is_file():
        return "README not found"
    return p.read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
