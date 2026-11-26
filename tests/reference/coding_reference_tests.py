#!/usr/bin/env python3
"""Harness-owned reference tests for the coding profile. Not shown to the model."""
import json, subprocess, sys

WORK = sys.argv[1]
SOL = WORK + "/solution.py"

VISIBLE = [
  {"name": "basic", "input": [{"id":1,"status":"READY","tags":["Python","API"]},{"id":2,"status":"HOLD","tags":["python"]}],
   "expected": {"ready":[1],"holds":1,"tag_index":{"python":[1,2],"api":[1]},"rejected":[]}},
  {"name": "missing_field", "input": [{"id":3,"status":"READY"},{"id":4,"status":"HOLD","tags":["x"]}],
   "expected": {"ready":[],"holds":1,"tag_index":{"x":[4]},"rejected":[0]}},
]

HIDDEN = [
  {"name": "case_dedup", "input": [{"id":5,"status":"READY","tags":["Go","go"," GO "]},{"id":6,"status":"READY","tags":["go"]}],
   "expected": {"ready":[5,6],"holds":0,"tag_index":{"go":[5,6]},"rejected":[]}},
  {"name": "wrong_types", "input": [{"id":"7","status":"READY","tags":[]},{"id":8,"status":"HOLD","tags":["Y"]}],
   "expected": {"ready":[],"holds":1,"tag_index":{"y":[8]},"rejected":[0]}},
  {"name": "unknown_status_empty_tag", "input": [{"id":9,"status":"DONE","tags":["Z",""]},{"id":10,"status":"READY","tags":[""]}],
   "expected": {"ready":[10],"holds":0,"tag_index":{"z":[9]},"rejected":[]}},
  {"name": "empty_input", "input": [],
   "expected": {"ready":[],"holds":0,"tag_index":{},"rejected":[]}},
  {"name": "bool_id", "input": [{"id":True,"status":"READY","tags":["Q"]}],
   "expected": {"ready":[],"holds":0,"tag_index":{},"rejected":[0]}},
]

def run_case(c):
    try:
        p = subprocess.run([sys.executable, SOL], input=json.dumps(c["input"]),
                           capture_output=True, text=True, timeout=10, cwd=WORK)
    except Exception as e:
        return False, "exec error: " + str(e)[:160]
    if p.returncode != 0:
        return False, "exit " + str(p.returncode) + " stderr=" + p.stderr[:160]
    try:
        got = json.loads(p.stdout)
    except Exception:
        return False, "bad json: " + p.stdout[:160]
    if got != c["expected"]:
        return False, "expected " + json.dumps(c["expected"], sort_keys=True) + " got " + json.dumps(got, sort_keys=True)
    return True, "ok"

fails = 0
for label, group in (("VISIBLE", VISIBLE), ("HIDDEN", HIDDEN)):
    for c in group:
        ok, msg = run_case(c)
        print("[{}] {} {}: {}".format(label, "PASS" if ok else "FAIL", c["name"], msg))
        if not ok:
            fails += 1
print("SUMMARY visible={} hidden={} total_fail={}".format(len(VISIBLE), len(HIDDEN), fails))
sys.exit(1 if fails else 0)
