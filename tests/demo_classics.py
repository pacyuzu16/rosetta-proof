import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rosetta_proof.probe import probe
from rosetta_proof.generators import Spec

D = Path("rosetta_proof/corpus/_demo")
SPECS = [
    Spec("top_n",      ["list[int]", "int"], budget=80),
    Spec("wrap_index", ["int", "int"],       budget=80),
    Spec("truncate",   ["str", "int"],       budget=80),
    Spec("round_half", ["float"],            budget=40),
]

print(f"{'FUNCTION':<12} {'EQUIV':>8}   DIVERGENCE CLASSES")
print("-" * 78)
tot_c = tot_d = 0
reports = []
for spec in SPECS:
    r = probe(D / "ref.py", D / "cand.mjs", spec, seed=7)
    reports.append(r)
    if r.infra_error:
        print(f"{spec.fn:<12}  INFRA: {r.infra_error}"); continue
    tot_c += r.total; tot_d += r.divergent
    classes = ", ".join(f"{k}×{v}" for k, v in sorted(r.classes.items(), key=lambda x: -x[1])) or "-none-"
    print(f"{r.fn:<12} {r.equivalence_rate:>7.0%}   {classes}")

print("-" * 78)
print(f"{'TOTAL':<12} {1-tot_d/tot_c:>7.0%}   {tot_d} divergent of {tot_c} cases\n")
print("Smallest input that exposes each bug:")
for r in reports:
    for f in r.first_failures:
        print(f"  {r.fn}({f.args_repr})")
        print(f"      {f.detail}")
