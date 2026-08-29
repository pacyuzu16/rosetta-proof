"""Differential probe: generate inputs, run both implementations, classify.

This is the verification tool the agents call. It is deliberately free of any
LLM: given two files it returns a verdict that is reproducible from a seed, so
every claim the agent makes downstream is backed by something a judge can rerun.
"""

from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass, field, asdict
from pathlib import Path

from . import compare, sandbox
from .generators import Spec, generate
from .runners.py_runner import encode


@dataclass
class CaseOutcome:
    index: int
    args_repr: str
    equal: bool
    klass: str | None
    detail: str
    notes: list[str] = field(default_factory=list)


def _carries_unsafe_int(args) -> bool:
    """Did an argument already exceed what a JS double can hold?

    If so, the value was destroyed crossing the boundary and the function never
    saw the number Python saw. No translation can recover that -- it is a
    property of the interface, not of the port. Counting it as a translation
    failure is what sent the repair agent on an unwinnable quest for two rounds
    while it rewrote code that was already correct.
    """
    stack = list(args)
    while stack:
        v = stack.pop()
        if isinstance(v, bool):
            continue
        if isinstance(v, int) and abs(v) > 2**53:
            return True
        if isinstance(v, (list, tuple, set, frozenset)):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.keys())
            stack.extend(v.values())
    return False


@dataclass
class ProbeReport:
    fn: str
    total: int
    equal: int
    divergent: int
    silent: int              # JS returned a value, and it was wrong
    boundary: int            # lossy at the language boundary, unfixable in code
    classes: dict            # class -> count
    soft_notes: dict         # softened-idiom class -> count
    first_failures: list     # one representative CaseOutcome per class
    py_wall_s: float
    js_wall_s: float
    infra_error: str | None = None
    seed: int = 0
    mode: str = "pragmatic"

    @property
    def equivalence_rate(self) -> float:
        return self.equal / self.total if self.total else 0.0

    @property
    def fidelity_rate(self) -> float:
        """Equivalence with boundary-lossy cases set aside. Reported alongside
        the raw rate, never instead of it -- the loss is real, it just is not
        the translation's fault."""
        return (self.equal + self.boundary) / self.total if self.total else 0.0

    @property
    def silent_rate(self) -> float:
        """The headline number. A divergence where JS *threw* is survivable --
        something crashes and someone investigates. A divergence where JS
        returned a confident wrong value reaches the user as a fact."""
        return self.silent / self.total if self.total else 0.0

    def summary(self) -> str:
        if self.infra_error:
            return f"{self.fn}: INFRA ERROR - {self.infra_error}"
        head = (f"{self.fn}: {self.equal}/{self.total} equivalent "
                f"({self.equivalence_rate:.1%})")
        if self.classes:
            head += "  | " + ", ".join(f"{k}x{v}" for k, v in
                                       sorted(self.classes.items(), key=lambda x: -x[1]))
        return head

    def to_dict(self) -> dict:
        d = asdict(self)
        d["equivalence_rate"] = self.equivalence_rate
        return d


def probe(py_path: Path, js_path: Path, spec: Spec, *, seed: int = 0,
          mode: str = "pragmatic", weights: dict | None = None,
          timeout_s: float = 15.0) -> ProbeReport:
    arg_lists = generate(spec, seed=seed, weights=weights)

    try:
        cases = [[encode(a) for a in args] for args in arg_lists]
    except Exception as e:
        return ProbeReport(spec.fn, 0, 0, 0, 0, 0, {}, {}, [], 0.0, 0.0,
                           infra_error=f"could not encode inputs: {e}", seed=seed, mode=mode)

    pr = sandbox.run_python(Path(py_path), spec.fn, cases, timeout_s=timeout_s)
    jr = sandbox.run_node(Path(js_path), spec.fn, cases, timeout_s=timeout_s)

    if not pr.usable or not jr.usable:
        return ProbeReport(spec.fn, len(cases), 0, 0, 0, 0, {}, {}, [],
                           pr.wall_s, jr.wall_s,
                           infra_error=(pr.infra_error or jr.infra_error),
                           seed=seed, mode=mode)

    def _all_import_failed(results):
        bad = [r for r in results if not r.get("ok")
               and r.get("error", {}).get("phase") == "import"]
        return len(bad) == len(results) and results

    for side, res in (("python", pr.results), ("javascript", jr.results)):
        if _all_import_failed(res):
            msg = res[0]["error"]["message"][:200]
            return ProbeReport(spec.fn, len(arg_lists), 0, 0, 0, 0, {}, {}, [],
                               pr.wall_s, jr.wall_s, seed=seed, mode=mode,
                               infra_error=f"{side} module failed to load: {msg}")

    classes: Counter = Counter()
    softs: Counter = Counter()
    firsts: dict[str, CaseOutcome] = {}
    equal = silent = boundary = 0

    for i, (args, p, j) in enumerate(zip(arg_lists, pr.results, jr.results)):
        v = compare.compare_results(p, j, mode=mode)
        for n in v.notes:
            softs[n.split("@")[0]] += 1
        if v.equal:
            equal += 1
            continue
        k = v.divergence.klass
        if k == "int_precision" and _carries_unsafe_int(args):
            k = "boundary_precision"
            boundary += 1
        classes[k] += 1
        if j.get("ok"):
            silent += 1
        if k not in firsts:
            firsts[k] = CaseOutcome(i, _rep(args), False, k, str(v.divergence), v.notes)

    return ProbeReport(
        fn=spec.fn, total=len(arg_lists), equal=equal,
        divergent=len(arg_lists) - equal, silent=silent, boundary=boundary,
        classes=dict(classes),
        soft_notes=dict(softs), first_failures=list(firsts.values()),
        py_wall_s=pr.wall_s, js_wall_s=jr.wall_s, seed=seed, mode=mode)


def _rep(args, limit: int = 90) -> str:
    try:
        s = ", ".join(repr(a) for a in args)
    except Exception:
        s = "<unrepresentable>"
    return s if len(s) <= limit else s[:limit] + "..."
