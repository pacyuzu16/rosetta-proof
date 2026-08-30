"""The cross-language equivalence relation.

Two programs written in two languages never produce byte-identical values, so
"are these outputs the same?" is not a JSON diff -- it is a judgement call that
has to be written down explicitly. This module is that judgement, made
mechanical and auditable.

Two modes:

  pragmatic (default)  A faithful translation is allowed to differ where the
                       target language has no equivalent construct: a Python
                       tuple lands as a JS array, None lands as null or
                       undefined, int 5 and float 5.0 are one number in JS.
                       These are recorded as *notes*, not failures.

  strict               Every one of the above is a divergence. Used to measure
                       how much of the "equal" verdict rests on our own
                       leniency -- see docs/equivalence.md.

Everything else -- lost integer precision, a flipped zero sign, a collided
object key, a swapped error type -- is a real divergence and is classified,
because the class is what tells the repair agent what to actually fix.
"""

from __future__ import annotations

import math
import struct
import unicodedata
from dataclasses import dataclass, field
from fractions import Fraction

TAG = "$"
NUMERIC = {"int", "f64"}
CONTAINER = {"list", "tuple", "set", "dict"}

# Divergence classes. Ordered roughly by how badly they bite in production.
CLASSES = [
    "int_precision",        # JS double silently rounded a Python big integer
    "numeric_value",        # genuinely different numbers
    "float_epsilon",        # same to ~1e-9; usually accumulation order
    "sign_of_zero",         # -0.0 vs 0.0
    "nan_mismatch",         # NaN on one side only
    "dict_key_collision",   # distinct Python keys collapsed into one JS key
    "missing_key",
    "extra_key",
    "length",
    "shape",                # container kinds genuinely differ
    "string_value",
    "unicode_normalization",
    "bytes_value",
    "error_vs_value",       # one threw, the other returned
    "error_type",           # both threw, different class
    "opaque",               # value could not be represented on the wire
]

# Recorded, but tolerated in pragmatic mode.
SOFT_CLASSES = ["tuple_vs_list", "null_vs_undefined", "int_vs_float",
                "dict_key_coercion", "dict_key_order", "set_order"]


@dataclass
class Divergence:
    klass: str
    path: str
    left: str
    right: str

    def __str__(self) -> str:
        where = self.path or "<return>"
        return f"[{self.klass}] at {where}: python={self.left} js={self.right}"


@dataclass
class Verdict:
    equal: bool
    divergence: Divergence | None = None
    notes: list[str] = field(default_factory=list)


def kind(v) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, str):
        return "str"
    if isinstance(v, dict):
        return v.get(TAG, "dict_literal")
    return "unknown"


def _exact(v):
    """Numeric tag -> exact value. Returns Fraction, or a marker for non-finite."""
    k = kind(v)
    if k == "int":
        return Fraction(int(v["v"]))
    raw = struct.unpack(">d", bytes.fromhex(v["v"]))[0]
    if math.isnan(raw):
        return "nan"
    if math.isinf(raw):
        return "inf+" if raw > 0 else "inf-"
    return Fraction(raw)


def _neg_zero(v) -> bool:
    return kind(v) == "f64" and v["v"] == "8000000000000000"


def _short(v, limit: int = 60) -> str:
    k = kind(v)
    if k == "int":
        s = v["v"]
    elif k == "f64":
        e = _exact(v)
        s = e if isinstance(e, str) else repr(float(e))
        if _neg_zero(v):
            s = "-0.0"
    elif k in ("null", "bool", "str"):
        s = repr(v)
    elif k in CONTAINER:
        s = f"{k}(len={len(v['v'])})"
    else:
        s = str(v)[:limit]
    s = str(s)
    return s if len(s) <= limit else s[:limit] + "..."


def _canon_key(v) -> str:
    """Stable textual identity of a value, for dict keys and set membership."""
    k = kind(v)
    if k == "int":
        return "n:" + v["v"]
    if k == "f64":
        e = _exact(v)
        if isinstance(e, str):
            return "n:" + e
        return "n:" + (str(e.numerator) if e.denominator == 1 else f"{e.numerator}/{e.denominator}")
    if k == "str":
        return "s:" + v
    if k == "bool":
        return "b:" + str(v)
    if k == "null":
        return "null"
    if k == "undef":
        return "undef"
    if k in ("list", "tuple", "set"):
        parts = [_canon_key(x) for x in v["v"]]
        if k == "set":
            parts.sort()
        return k + "[" + ",".join(parts) + "]"
    if k == "dict":
        return "dict{" + ",".join(sorted(f"{_canon_key(a)}={_canon_key(b)}" for a, b in v["v"])) + "}"
    if k == "bytes":
        return "y:" + v["v"]
    return "o:" + str(v)


def _js_key_string(v) -> str:
    """The string JavaScript would use for this value as an object key.

    `obj[k]` runs ToPropertyKey, so every non-string key becomes a string --
    and not the string Python would print. `None` is "null", `True` is "true",
    and an integral float drops its ".0". Getting this wrong invents
    `missing_key` divergences on translations that are perfectly correct.
    """
    k = kind(v)
    if k == "str":
        return v
    if k == "null":
        return "null"
    if k == "undef":
        return "undefined"
    if k == "bool":
        return "true" if v else "false"
    if k == "int":
        return v["v"]
    if k == "f64":
        e = _exact(v)
        if e == "nan":
            return "NaN"
        if e == "inf+":
            return "Infinity"
        if e == "inf-":
            return "-Infinity"
        f = float(e)
        # JS prints integral doubles without a fraction, up to 1e21.
        if f == int(f) and abs(f) < 1e21:
            return str(int(f))
        return repr(f)
    return _canon_key(v)


def compare(left, right, mode: str = "pragmatic") -> Verdict:
    """Compare a Python-side tagged value against a JS-side tagged value."""
    notes: list[str] = []
    d = _cmp(left, right, "", mode, notes)
    return Verdict(equal=d is None, divergence=d, notes=notes)


def _soft(klass: str, path: str, mode: str, notes: list[str], left, right):
    """Tolerated in pragmatic mode, a divergence in strict mode."""
    notes.append(f"{klass}@{path or '<return>'}")
    if mode == "strict":
        return Divergence(klass, path, _short(left), _short(right))
    return None


def _cmp(a, b, path: str, mode: str, notes: list[str]) -> Divergence | None:
    ka, kb = kind(a), kind(b)

    # --- null / undefined -------------------------------------------------
    if ka == "null" and kb == "undef":
        return _soft("null_vs_undefined", path, mode, notes, a, b)
    if ka == "undef" and kb == "null":
        return _soft("null_vs_undefined", path, mode, notes, a, b)
    if ka == "null" and kb == "null":
        return None

    # --- numbers ----------------------------------------------------------
    if ka in NUMERIC and kb in NUMERIC:
        return _cmp_num(a, b, ka, kb, path, mode, notes)

    if ka == "bool" or kb == "bool":
        # JS truthiness makes bool/number confusion a real translation bug,
        # so it is never softened.
        if ka != kb or a != b:
            return Divergence("shape" if ka != kb else "numeric_value", path, _short(a), _short(b))
        return None

    # --- strings ----------------------------------------------------------
    if ka == "str" and kb == "str":
        if a == b:
            return None
        if unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b):
            return Divergence("unicode_normalization", path, _short(a), _short(b))
        return Divergence("string_value", path, _short(a), _short(b))

    if ka == "bytes" and kb == "bytes":
        return None if a["v"] == b["v"] else Divergence("bytes_value", path, _short(a), _short(b))

    # --- sequences --------------------------------------------------------
    if ka in ("list", "tuple") and kb in ("list", "tuple"):
        if ka != kb:
            d = _soft("tuple_vs_list", path, mode, notes, a, b)
            if d:
                return d
        return _cmp_seq(a["v"], b["v"], path, mode, notes)

    if ka == "set" and kb == "set":
        return _cmp_set(a["v"], b["v"], path, mode, notes)

    # A Python set translated as a JS array is a plausible idiom; compare
    # unordered rather than declaring a shape mismatch.
    if ka == "set" and kb == "list":
        d = _soft("set_order", path, mode, notes, a, b)
        return d or _cmp_set(a["v"], b["v"], path, mode, notes)

    # --- mappings ---------------------------------------------------------
    if ka == "dict" and kb == "dict":
        return _cmp_dict(a["v"], b["v"], path, mode, notes)

    if ka == "opaque" or kb == "opaque":
        return Divergence("opaque", path, _short(a), _short(b))

    return Divergence("shape", path, f"{ka}:{_short(a)}", f"{kb}:{_short(b)}")


def _cmp_num(a, b, ka, kb, path, mode, notes) -> Divergence | None:
    va, vb = _exact(a), _exact(b)

    if isinstance(va, str) or isinstance(vb, str):   # nan / inf involved
        if va != vb:
            return Divergence("nan_mismatch" if "nan" in (va, vb) else "numeric_value",
                              path, _short(a), _short(b))
        return None

    if va == vb:
        if va == 0 and _neg_zero(a) != _neg_zero(b):
            # Real: distinguishes 1/-0.0 == -inf from 1/0.0 == +inf.
            return Divergence("sign_of_zero", path, _short(a), _short(b))
        if ka != kb:
            d = _soft("int_vs_float", path, mode, notes, a, b)
            if d:
                return d
        return None

    # Values genuinely differ -- work out why, because the class drives repair.
    denom = max(abs(va), abs(vb))
    rel = abs(va - vb) / denom if denom else Fraction(0)
    near = rel < Fraction(1, 10**9)

    # Beyond 2^53 a double cannot hold consecutive integers. A near-miss there
    # is precision loss, not arithmetic drift -- and the two need different
    # fixes (BigInt vs. reordering), so the classes stay separate.
    if denom > 2**53 and near and "int" in (ka, kb):
        return Divergence("int_precision", path, _short(a), _short(b))

    # Exact round-trip: JS holds precisely the double nearest the Python int.
    if ka == "int" and kb == "f64":
        try:
            if Fraction(float(va)) == vb:
                return Divergence("int_precision", path, _short(a), _short(b))
        except (OverflowError, ValueError):
            return Divergence("int_precision", path, _short(a), _short(b))

    if near:
        return Divergence("float_epsilon", path, _short(a), _short(b))

    return Divergence("numeric_value", path, _short(a), _short(b))


def _cmp_seq(xs, ys, path, mode, notes) -> Divergence | None:
    if len(xs) != len(ys):
        return Divergence("length", path, f"len={len(xs)}", f"len={len(ys)}")
    for i, (x, y) in enumerate(zip(xs, ys)):
        d = _cmp(x, y, f"{path}[{i}]", mode, notes)
        if d:
            return d
    return None


def _cmp_set(xs, ys, path, mode, notes) -> Divergence | None:
    cx = sorted(_canon_key(x) for x in xs)
    cy = sorted(_canon_key(y) for y in ys)
    if len(cx) != len(cy):
        return Divergence("length", path, f"len={len(cx)}", f"len={len(cy)}")
    if cx != cy:
        only_l = [k for k in cx if k not in cy][:3]
        only_r = [k for k in cy if k not in cx][:3]
        return Divergence("missing_key", path, str(only_l), str(only_r))
    return None


def _cmp_dict(xs, ys, path, mode, notes) -> Divergence | None:
    """Python dict vs JS object/Map.

    JS object keys are strings, so a Python dict keyed by 1 and "1" collapses
    to a single entry. That is silent data loss and gets its own class.
    """
    lm, coerced = {}, False
    for k, v in xs:
        if kind(k) != "str":
            coerced = True
        # Mirror the coercion JS would have applied, so keys line up.
        lm["s:" + _js_key_string(k)] = v

    # A JS Map keeps non-string keys, so normalise that side the same way.
    rm = {"s:" + _js_key_string(k): v for k, v in ys}

    if len(lm) < len({_canon_key(k) for k, _ in xs}):
        return Divergence("dict_key_collision", path,
                          f"{len({_canon_key(k) for k, _ in xs})} distinct keys",
                          f"{len(lm)} after string coercion")

    if coerced:
        d = _soft("dict_key_coercion", path, mode, notes, xs[0][0] if xs else None, None)
        if d:
            return d

    missing = [k for k in lm if k not in rm]
    if missing:
        return Divergence("missing_key", path, str(missing[:3]), "absent")
    extra = [k for k in rm if k not in lm]
    if extra:
        return Divergence("extra_key", path, "absent", str(extra[:3]))

    if [k for k, _ in xs] and list(lm.keys()) != list(rm.keys()):
        d = _soft("dict_key_order", path, mode, notes, None, None)
        if d:
            return d

    for k, v in lm.items():
        d = _cmp(v, rm[k], f"{path}.{k[2:]}", mode, notes)
        if d:
            return d
    return None


def compare_results(pr: dict, jr: dict, mode: str = "pragmatic") -> Verdict:
    """Compare one case's outcome, where either side may have thrown."""
    if pr.get("ok") and jr.get("ok"):
        return compare(pr["value"], jr["value"], mode)

    if pr.get("ok") != jr.get("ok"):
        return Verdict(False, Divergence(
            "error_vs_value", "",
            _short(pr["value"]) if pr.get("ok") else f"raised {pr['error']['type']}",
            _short(jr["value"]) if jr.get("ok") else f"raised {jr['error']['type']}"))

    # A module that will not load is broken tooling, not agreeing behaviour.
    # Without this, two import failures compare "equal" and a missing file
    # reports as a flawless translation.
    phases = {pr["error"].get("phase"), jr["error"].get("phase")}
    if "import" in phases:
        return Verdict(False, Divergence(
            "import_error", "",
            f"{pr['error']['type']}: {pr['error']['message'][:60]}",
            f"{jr['error']['type']}: {jr['error']['message'][:60]}"))

    # Both raised at call time. Equivalent intent counts as equal.
    pt, jt = pr["error"]["type"], jr["error"]["type"]
    if _same_error_family(pt, jt, mode):
        return Verdict(True, None, [f"error_family@{pt}/{jt}"])
    return Verdict(False, Divergence("error_type", "", pt, jt))


# Python and JS name the same failure differently; equivalent intent is equal.
_ERROR_FAMILIES = [
    {"ValueError", "RangeError", "TypeError", "AssertionError"},
    {"TypeError", "TypeError"},
    {"KeyError", "IndexError", "RangeError", "ReferenceError"},
    {"ZeroDivisionError", "RangeError"},
    {"RecursionError", "RangeError"},
    {"OverflowError", "RangeError"},
    {"Timeout"},
]


def _same_error_family(a: str, b: str, mode: str = "pragmatic") -> bool:
    if a == b:
        return True
    # JavaScript has no counterpart for most Python exception types, so a bare
    # `Error` is what a careful translator throws. Counting that as a
    # divergence penalises a correct translation for a difference the target
    # language forces -- the same reasoning that softens tuple-vs-array.
    # Strict mode still demands an exact match.
    if mode != "strict" and (a == "Error" or b == "Error"):
        return True
    return any(a in fam and b in fam for fam in _ERROR_FAMILIES)
