"""Every task must run cleanly on the Python side before any translation
exists -- otherwise a later 'divergence' might just be our own broken corpus."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rosetta_proof.corpus.manifest import TASKS, task_path
from rosetta_proof.generators import generate
from rosetta_proof.runners.py_runner import encode
from rosetta_proof import sandbox

print(f"{'TASK':<19}{'CASES':>6}{'OK':>6}{'RAISED':>8}{'CRASH':>7}  {'ms':>5}  DIFFICULTY")
print("-" * 78)
bad = 0
for t in TASKS:
    spec = t["spec"]
    args = generate(spec, seed=7)
    cases = [[encode(a) for a in row] for row in args]
    r = sandbox.run_python(task_path(t["id"]), spec.fn, cases, timeout_s=30)
    if not r.usable:
        print(f"{t['id']:<19}  INFRA {r.infra_error}"); bad += 1; continue
    ok = sum(1 for x in r.results if x.get("ok"))
    raised = sum(1 for x in r.results if not x.get("ok")
                 and x["error"]["type"] not in ("Timeout", "WireDecodeError"))
    crash = len(r.results) - ok - raised
    flag = "  <-- harness crash" if crash else ""
    if crash: bad += 1
    print(f"{t['id']:<19}{len(cases):>6}{ok:>6}{raised:>8}{crash:>7}  {r.wall_s*1000:>5.0f}  {t['difficulty']}{flag}")
print("-" * 78)
print("corpus sanity:", "FAILED" if bad else "all 12 tasks execute cleanly")
sys.exit(1 if bad else 0)
