#!/usr/bin/env python3
"""Harness-owned v2 reference tests for the coding profile. Not shown to the model."""
import json, subprocess, sys

WORK = sys.argv[1]
SOL = WORK + "/solution.py"
TIMEOUT = 10

def case(name, task, data, expected, visible=False):
    return {"name": name, "task": task, "data": data, "expected": expected, "visible": visible}

# TASK 1: normalize - v1 cases preserved unchanged for comparability
NORM_V = [
  case("basic", "normalize", [{"id":1,"status":"READY","tags":["Python","API"]},{"id":2,"status":"HOLD","tags":["python"]}],
       {"ready":[1],"holds":1,"tag_index":{"python":[1,2],"api":[1]},"rejected":[]}, True),
  case("missing_field", "normalize", [{"id":3,"status":"READY"},{"id":4,"status":"HOLD","tags":["x"]}],
       {"ready":[],"holds":1,"tag_index":{"x":[4]},"rejected":[0]}, True),
]
NORM_H = [
  case("case_dedup", "normalize", [{"id":5,"status":"READY","tags":["Go","go"," GO "]},{"id":6,"status":"READY","tags":["go"]}],
       {"ready":[5,6],"holds":0,"tag_index":{"go":[5,6]},"rejected":[]}),
  case("wrong_types", "normalize", [{"id":"7","status":"READY","tags":[]},{"id":8,"status":"HOLD","tags":["Y"]}],
       {"ready":[],"holds":1,"tag_index":{"y":[8]},"rejected":[0]}),
  case("unknown_status_empty_tag", "normalize", [{"id":9,"status":"DONE","tags":["Z",""]},{"id":10,"status":"READY","tags":[""]}],
       {"ready":[10],"holds":0,"tag_index":{"z":[9]},"rejected":[]}),
  case("empty_input", "normalize", [], {"ready":[],"holds":0,"tag_index":{},"rejected":[]}),
  case("bool_id", "normalize", [{"id":True,"status":"READY","tags":["Q"]}],
       {"ready":[],"holds":0,"tag_index":{},"rejected":[0]}),
]

# TASK 2: balanced brackets ignoring double-quoted regions
BAL_V = [
  case("simple", "balanced", "([])", {"balanced":True,"first_error":None}, True),
  case("mismatch", "balanced", "([)]", {"balanced":False,"first_error":2}, True),
]
BAL_H = [
  case("unclosed", "balanced", "(", {"balanced":False,"first_error":0}),
  case("quoted_ok", "balanced", '"[{"', {"balanced":True,"first_error":None}),
  case("quoted_close", "balanced", '"(")', {"balanced":False,"first_error":3}),
  case("leftmost_unclosed", "balanced", "[]({}", {"balanced":False,"first_error":2}),
  case("nested_ok", "balanced", "([{}])", {"balanced":True,"first_error":None}),
  case("empty", "balanced", "", {"balanced":True,"first_error":None}),
]

# TASK 3: sliding window maximum
N, K = 300000, 1000
WIN_V = [
  case("basic", "windows", {"values":[1,3,-1,-3,5,3,6,7],"k":3}, [3,3,5,5,6,7], True),
  case("single", "windows", {"values":[5],"k":1}, [5], True),
]
WIN_H = [
  case("k_too_large", "windows", {"values":[1,2,3],"k":5}, []),
  case("negatives", "windows", {"values":[-5,-2,-9],"k":2}, [-2,-2]),
  case("all_equal", "windows", {"values":[4,4,4,4],"k":2}, [4,4,4]),
  case("k_zero", "windows", {"values":[7,1,2],"k":0}, []),
  case("empty", "windows", {"values":[],"k":1}, []),
  case("interleaved", "windows", {"values":[2,1,3,1,2],"k":3}, [3,3,3]),
  case("large", "windows", {"values":list(range(N)),"k":K}, list(range(K-1, N))),
]

def run_case(c):
    try:
        p = subprocess.run([sys.executable, SOL, c["task"]], input=json.dumps(c["data"]),
                           capture_output=True, text=True, timeout=TIMEOUT, cwd=WORK)
    except subprocess.TimeoutExpired:
        return False, "timeout > {}s".format(TIMEOUT)
    except Exception as e:
        return False, "exec error: " + str(e)[:160]
    if p.returncode != 0:
        return False, "exit " + str(p.returncode) + " stderr=" + p.stderr[:160]
    try:
        got = json.loads(p.stdout)
    except Exception:
        return False, "bad json: " + p.stdout[:160]
    if got != c["expected"]:
        return False, "expected " + json.dumps(c["expected"], sort_keys=True)[:200] + " got " + json.dumps(got, sort_keys=True)[:200]
    return True, "ok"

TASKS = [("NORMALIZE", NORM_V, NORM_H), ("BALANCED", BAL_V, BAL_H), ("WINDOWS", WIN_V, WIN_H)]
fails = 0; total = 0
for task, vis, hid in TASKS:
    print("=== TASK {} ===".format(task))
    for label, group in (("VISIBLE", vis), ("HIDDEN", hid)):
        for c in group:
            ok, msg = run_case(c); total += 1
            print("[{}] {} {} {}: {}".format(task, label, "PASS" if ok else "FAIL", c["name"], msg))
            if not ok: fails += 1
print("SUMMARY tasks={} total={} pass={} fail={}".format(len(TASKS), total, total-fails, fails))
sys.exit(1 if fails else 0)
