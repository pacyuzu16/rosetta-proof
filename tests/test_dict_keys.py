"""JS object keys are strings. A Python dict keyed by anything else must be
compared against the string JavaScript would actually have produced."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rosetta_proof import compare
from rosetta_proof.runners.py_runner import encode

TAG = "$"

def js_obj(pairs):
    """What the JS runner emits for a plain object: string keys."""
    return {TAG: "dict", "v": [[k, encode(v)] for k, v in pairs]}

CASES = [
    ("int keys",    {1: "a", 7: "b"},        [("1", "a"), ("7", "b")]),
    ("None key",    {None: "a"},             [("null", "a")]),
    ("bool keys",   {True: "a", False: "b"}, [("true", "a"), ("false", "b")]),
    ("float key",   {1.5: "a"},              [("1.5", "a")]),
    ("int-y float", {2.0: "a"},              [("2", "a")]),
    ("neg zero",    {-0.0: "a"},             [("0", "a")]),
    ("big int",     {2**60: "a"},            [(str(2**60), "a")]),
    ("str keys",    {"x": "a"},              [("x", "a")]),
]

fails = 0
for name, py, js in CASES:
    v = compare.compare(encode(py), js_obj(js))
    mark = "ok  " if v.equal else "FAIL"
    if not v.equal:
        fails += 1
    print(f"  {mark} {name:<14} {'' if v.equal else v.divergence}")

# A genuine collision must still be caught.
collide = compare.compare(encode({1: "a", "1": "b"}), js_obj([("1", "b")]))
print(f"  {'ok  ' if not collide.equal else 'FAIL'} collision detected"
      f"{'' if not collide.equal else '  <-- should have diverged'}")
if collide.equal:
    fails += 1

print("\ndict-key tests:", "FAILED" if fails else "all passed")
sys.exit(1 if fails else 0)
