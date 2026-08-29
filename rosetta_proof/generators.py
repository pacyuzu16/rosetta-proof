"""Type-aware adversarial input generation.

Random fuzzing wastes an execution budget: for `def half(n)`, a thousand random
integers all exercise the same code path. The bugs live at boundaries the two
languages disagree about, so this module carries an explicit catalogue of those
boundaries -- the "landmines" -- and spends the budget there.

Every landmine below corresponds to a real, documented Python/JS divergence:

  2**53          doubles stop holding consecutive integers
  -0.0           1/-0.0 is -inf, 1/0.0 is +inf
  negative ints  -7 // 2 == -4 in Python, Math.trunc gives -3
  -7 % 3         2 in Python, -1 in JS
  astral chars   len("MUSICAL SYMBOL G CLEF") is 1 in Python, 2 in JS
  combining      "e"+U+0301 vs U+00E9 compare unequal until normalised
  "10" vs 10     JS Array.sort() is lexicographic by default
  dict keys      Python {1: a, "1": b} collapses to one key as a JS object

Generation is deterministic given a seed, and one-factor-at-a-time: a landmine
is placed in one parameter while the others hold typical values, so a failing
case names its own culprit instead of requiring a bisect.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

# --- the catalogue ------------------------------------------------------

INT_LANDMINES = [
    0, 1, -1, 2, -2, 3, -3, 7, -7, 10, -10,
    127, 128, 255, 256,
    2**31 - 1, 2**31, -(2**31),
    2**53 - 1, 2**53, 2**53 + 1, -(2**53) - 1,
    2**63 - 1, -(2**63),
    10**18, 10**20, -(10**20),
]

FLOAT_LANDMINES = [
    0.0, -0.0, 1.0, -1.0, 0.5, -0.5, 0.1, 0.3, 1 / 3,
    2.0**53, 2.0**53 + 2, 1e-308, 5e-324, 1e308,
    float("inf"), float("-inf"), float("nan"),
    -1.5, 1.5, 2.5, -2.5,          # banker's rounding disagreements
    1e16, 1e21,                     # JS flips to exponential notation at 1e21
]

STR_LANDMINES = [
    "", " ", "a", "A", "0", "1", "10", "9", "01", " 1 ",
    "\n", "\t", "\\", '"', "'", "\x00",
    "é",                    # U+00E9, precomposed
    "é",              # e + combining acute: equal after NFC, not before
    "\U0001D11E",           # astral: Python len 1, JS length 2
    "👨‍👩‍👧",    # ZWJ sequence
    "İ", "ß", "ﬁ",          # case-folding disagreements
    "‮RTL",            # bidi override
    "  padded  ",
    "a" * 1000,
    "null", "undefined", "NaN", "true",   # stringly-typed traps
]

BYTES_LANDMINES = [b"", b"\x00", b"\xff", b"\x00\xff\x7f", b"hello", bytes(range(256))]


@dataclass
class Spec:
    """Signature of the function under test."""
    fn: str
    params: list[str]                 # e.g. ["list[int]", "str"]
    notes: str = ""
    budget: int = 120                 # cases per implementation pair
    seeds: list = field(default_factory=list)   # hand-written realistic inputs
    correlate: list = field(default_factory=list)
    """Groups of parameter indices whose list lengths must agree.

    Without this, `rank_scores(names, scores)` spends most of its budget on
    mismatched lengths: both implementations raise ValueError, the comparator
    calls that equal, and the case teaches us nothing. Harmonising lengths
    buys back the budget for inputs that actually reach the function body."""

    def arity(self) -> int:
        return len(self.params)


# --- type language ------------------------------------------------------

_GENERIC = re.compile(r"^(\w+)\[(.+)\]$")


def _split_args(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def parse_type(t: str):
    t = t.strip()
    m = _GENERIC.match(t)
    if m:
        return m.group(1).lower(), _split_args(m.group(2))
    return t.lower(), []


# --- landmines ----------------------------------------------------------

def landmines(t: str) -> list:
    kind, args = parse_type(t)
    if kind == "int":
        return list(INT_LANDMINES)
    if kind == "float":
        return list(FLOAT_LANDMINES)
    if kind in ("num", "number"):
        return INT_LANDMINES[:14] + FLOAT_LANDMINES[:14]
    if kind == "str":
        return list(STR_LANDMINES)
    if kind == "bool":
        return [True, False]
    if kind == "bytes":
        return list(BYTES_LANDMINES)
    if kind == "optional":
        return [None] + landmines(args[0] if args else "any")
    if kind == "list":
        inner = args[0] if args else "any"
        im = landmines(inner)
        out = [[], [im[0]] if im else []]
        # Structural shapes that trip sorting, dedup and reduce.
        out.append(im[:6])
        out.append(list(reversed(im[:6])))
        out.append([im[0], im[0]] if im else [])       # duplicates
        out.append(im[:1] * 200)                        # long, uniform
        if inner in ("int", "num", "number"):
            out.append([10, 9, 1, 100, 2])              # JS lexicographic sort trap
            out.append([1, -1, 0, -0.0] if inner != "int" else [1, -1, 0])
        if inner == "str":
            out.append(["b", "a", "B", "A", "á", "z"])  # collation trap
        return out
    if kind == "dict":
        kt = args[0] if args else "str"
        vt = args[1] if len(args) > 1 else "any"
        km, vm = landmines(kt), landmines(vt)
        out = [{}, {km[0]: vm[0]} if km and vm else {}]
        if kt == "str":
            out.append({"a": vm[0], "b": vm[1 % len(vm)]})
            out.append({"1": vm[0], "01": vm[0], "1.0": vm[0]})
        if kt in ("int", "num", "number"):
            out.append({1: vm[0], 2: vm[0]})
        return out
    if kind == "any":
        return [None, 0, -0.0, "", [], {}, True, False, 1, "1", [1], {"a": 1}]
    return [None]


def _typical(t: str):
    """An unremarkable value, used to hold the other parameters steady."""
    kind, args = parse_type(t)
    return {
        "int": 3, "float": 2.5, "num": 3, "number": 3,
        "str": "hello", "bool": True, "bytes": b"abc",
    }.get(kind, {
        "list": [3, 1, 2], "dict": {"a": 1}, "any": 1, "optional": 1,
    }.get(kind, None))


def _random_value(t: str, rng: random.Random, depth: int = 0):
    kind, args = parse_type(t)
    if kind == "int":
        return rng.choice([rng.randint(-1000, 1000), rng.randint(-(2**60), 2**60)])
    if kind in ("float", "num", "number"):
        return rng.choice([rng.uniform(-1000, 1000), rng.uniform(-1, 1),
                           float(rng.randint(-(2**55), 2**55))])
    if kind == "str":
        alphabet = "abcXYZ019 é\U0001D11E\n\\"
        return "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
    if kind == "bool":
        return rng.choice([True, False])
    if kind == "bytes":
        return bytes(rng.randint(0, 255) for _ in range(rng.randint(0, 8)))
    if kind == "optional":
        return None if rng.random() < 0.3 else _random_value(args[0] if args else "any", rng, depth)
    if kind == "list":
        if depth > 2:
            return []
        inner = args[0] if args else "any"
        return [_random_value(inner, rng, depth + 1) for _ in range(rng.randint(0, 6))]
    if kind == "dict":
        if depth > 2:
            return {}
        kt, vt = (args + ["str", "any"])[:2]
        return {_random_value(kt, rng, depth + 1): _random_value(vt, rng, depth + 1)
                for _ in range(rng.randint(0, 4))}
    if kind == "any":
        return rng.choice([None, 0, 1, -0.0, "", "x", [], [1], {}, True])
    return None


def _key(args) -> str:
    try:
        return repr(args)
    except Exception:
        return str(id(args))


def generate(spec: Spec, seed: int = 0, weights: dict[int, float] | None = None) -> list[list]:
    """Produce argument lists for one function.

    `weights` optionally biases the per-parameter landmine budget -- the
    adaptive loop feeds back which parameter positions have historically
    produced divergences, so later rounds probe there harder.
    """
    rng = random.Random(seed)
    cases: list[list] = []
    seen: set[str] = set()

    def harmonize(args):
        for group in spec.correlate:
            idx = [i for i in group if i < len(args) and isinstance(args[i], list)]
            if len(idx) < 2:
                continue
            n = min(len(args[i]) for i in idx)
            for i in idx:
                args[i] = args[i][:n]
        return args

    def add(args, fix=True):
        args = harmonize(list(args)) if fix else list(args)
        k = _key(args)
        if k not in seen:
            seen.add(k)
            cases.append(args)

    # Hand-written realistic inputs come first. Generic type-driven fuzzing
    # cannot invent a well-formed record, and for functions with correlated
    # parameters (equal-length lists, say) random junk just makes both sides
    # raise -- which compares "equal" and teaches us nothing.
    for s in spec.seeds:
        add(s, fix=False)   # seeds are deliberate, mismatches included

    base = [_typical(t) for t in spec.params]
    add(base)

    # Phase 1 -- one landmine at a time, so a failure names its own culprit.
    order = sorted(range(spec.arity()),
                   key=lambda i: -(weights or {}).get(i, 1.0))
    for i in order:
        for lm in landmines(spec.params[i]):
            args = list(base)
            args[i] = lm
            add(args)

    # Phase 2 -- all-landmine combinations, for interaction bugs.
    if spec.arity() > 1:
        per = [landmines(t) for t in spec.params]
        for _ in range(min(40, spec.budget // 3)):
            add([rng.choice(p) for p in per])

    # Phase 3 -- random fuzz fills whatever budget remains.
    guard = 0
    while len(cases) < spec.budget and guard < spec.budget * 20:
        guard += 1
        add([_random_value(t, rng) for t in spec.params])

    return cases[:spec.budget]
