import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rosetta_proof import sandbox, compare
from rosetta_proof.runners.py_runner import encode

W = Path(__file__).resolve().parent / "fixtures"

def check(name, module_stem, fn, arg_lists, expect):
    cases = [[encode(a) for a in args] for args in arg_lists]
    p = sandbox.run_python(W / f"{module_stem}.py", fn, cases)
    j = sandbox.run_node(W / f"{module_stem}.mjs", fn, cases)
    assert p.usable and j.usable, f"infra: {p.infra_error} {j.infra_error}"
    print(f"\n== {name}  (py {p.wall_s*1000:.0f}ms / js {j.wall_s*1000:.0f}ms)")
    found = []
    for args, pr, jr in zip(arg_lists, p.results, j.results):
        v = compare.compare_results(pr, jr)
        mark = "OK  " if v.equal else "DIFF"
        detail = "" if v.equal else f"  {v.divergence}"
        notes = f"  notes={v.notes}" if v.notes else ""
        print(f"  {mark} {str(args)[:44]:<46}{detail}{notes}")
        if not v.equal:
            found.append(v.divergence.klass)
    assert found == expect, f"expected {expect}, got {found}"
    return found

# 1. A faithful translation must produce ZERO divergences despite tuple->array,
#    int->float and dict-key idiom differences.
check("faithful translation", "good", "summarize",
      [[[1, 2, 3], "a"], [[-5, 0, 5], "b"], [[7], "solo"], [[2, 2, 2], "flat"]],
      expect=[])

# 2. Silent bugs an eyeball review sails straight past.
check("big-int precision loss", "bad", "scale",
      [[2], [1000], [9007199254740993], [123456789012345678]],
      expect=["int_precision", "int_precision"])

check("floor vs truncate on negatives", "bad", "half",
      [[8], [7], [-7], [-1]],
      expect=["numeric_value", "numeric_value"])

print("\nsmoke: all assertions held")
