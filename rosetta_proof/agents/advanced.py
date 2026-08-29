"""The advanced arm: translate, verify, repair -- driven by execution evidence.

Four roles, each earning its place:

  translator  writes the port, carrying the learned pitfall library as context
  adversary   proposes inputs aimed at *this* function's logic, which generic
              type-driven fuzzing cannot invent
  repairer    is shown real failing cases and fixes the cause
  librarian   extracts what generalises, for the tasks that follow

The loop is closed by the differential probe, not by the model's own opinion of
its work. No round is accepted on the model's say-so: a repair is kept only if
measured equivalence actually improves, so a confident-but-worse rewrite is
rejected and the previous version survives.
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass, field
from pathlib import Path

from ..generators import Spec
from ..memory import PitfallMemory
from ..model import ModelClient, extract_code
from ..probe import ProbeReport, probe
from ..prompts import (ADVERSARY_SYSTEM, ADVERSARY_USER, LESSON_SYSTEM,
                       LESSON_USER, MEMORY_HEADER, REPAIR_SYSTEM, REPAIR_USER,
                       TRANSLATOR_SYSTEM, TRANSLATOR_USER)

MAX_EVIDENCE = 8


@dataclass
class Round:
    n: int
    action: str
    total: int = 0
    divergent: int = 0
    equivalence_rate: float = 0.0
    classes: dict = field(default_factory=dict)
    accepted: bool = True
    note: str = ""


@dataclass
class AdvancedResult:
    task_id: str
    final_js: str
    best: ProbeReport | None
    rounds: list[Round] = field(default_factory=list)
    lessons: list[str] = field(default_factory=list)
    trace: list[dict] = field(default_factory=list)
    cost_usd: float = 0.0


def _evidence(report: ProbeReport, limit: int = MAX_EVIDENCE) -> str:
    if not report or not report.first_failures:
        return "(no divergences)"
    lines = []
    for f in report.first_failures[:limit]:
        lines.append(f"  input: {f.args_repr}\n    {f.detail}")
    extra = len(report.first_failures) - limit
    if extra > 0:
        lines.append(f"  ... and {extra} further divergence classes")
    return "Failing cases (one per divergence class):\n" + "\n".join(lines)


def _step(trace, n, agent, action, r, note=""):
    trace.append({
        "step": n, "agent": agent, "action": action,
        "tokens": {"in": r.input_tokens, "out": r.output_tokens},
        "cached": r.cached, "cost_usd": round(r.cost_usd, 5),
        "latency_s": round(r.latency_s, 2), "note": note,
    })


def _ask_adversary(client, source, spec, task_id, trace, step) -> list:
    """Domain-aware inputs. Generic fuzzing cannot invent a well-formed CSV row
    or a tie in a leaderboard; this is where the LLM adds coverage a type
    signature cannot."""
    covered = ", ".join(spec.params) + " (boundaries, empties, unicode, 2**53)"
    r = client.complete(
        ADVERSARY_SYSTEM,
        [{"role": "user", "content": ADVERSARY_USER.format(
            source=source, covered=covered, n=12)}],
        max_tokens=2000, tag=f"adversary:{task_id}")
    _step(trace, step, "adversary", "propose-inputs", r)

    try:
        raw = extract_code(r.text, "json")
        # Python's json keeps integer literals exact, so a proposed 2**53+1
        # survives parsing intact -- which is the whole point of asking.
        proposed = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        return []

    out = []
    if isinstance(proposed, list):
        for row in proposed:
            if isinstance(row, list) and len(row) == spec.arity():
                out.append(row)
    return out[:12]


def translate_advanced(client: ModelClient, source: str, spec: Spec,
                       py_path: Path, work_dir: Path, memory: PitfallMemory,
                       *, task_id: str = "", max_rounds: int = 4,
                       seed: int = 7, use_adversary: bool = True) -> AdvancedResult:
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    js_path = work_dir / f"{task_id or spec.fn}.mjs"

    trace: list[dict] = []
    rounds: list[Round] = []
    # Divergences are fixed as we go, so by the end there may be nothing left
    # to learn from. Capture the evidence when it exists, or the librarian
    # invents plausible-sounding lessons from its priors instead of reporting
    # what was actually observed -- which would make the memory claim a lie.
    evidence_log: list[str] = []
    observed_classes: set[str] = set()
    cost0 = client.ledger.cost_usd
    step = 0

    # --- round 0: translate ------------------------------------------------
    lessons = memory.render()
    mem_block = MEMORY_HEADER.format(lessons=lessons) if lessons else ""
    step += 1
    r = client.complete(
        TRANSLATOR_SYSTEM,
        [{"role": "user", "content": TRANSLATOR_USER.format(
            source=source, memory=mem_block)}],
        tag=f"translate:{task_id}:mem={bool(lessons)}")
    _step(trace, step, "translator", "translate", r,
          note=f"{len(memory.lessons)} learned lessons in context")
    best_js = extract_code(r.text, "javascript")
    js_path.write_text(best_js, encoding="utf-8")

    active = spec
    best = probe(py_path, js_path, active, seed=seed)
    if best.divergent:
        evidence_log.append(_evidence(best))
        observed_classes.update(best.classes)
    rounds.append(Round(0, "translate", best.total, best.divergent,
                        best.equivalence_rate, dict(best.classes),
                        note=best.infra_error or ""))

    # --- adversarial widening ---------------------------------------------
    if use_adversary and not best.infra_error:
        step += 1
        proposed = _ask_adversary(client, source, spec, task_id, trace, step)
        if proposed:
            active = dataclasses.replace(
                spec, seeds=list(spec.seeds) + proposed,
                budget=spec.budget + len(proposed))
            widened = probe(py_path, js_path, active, seed=seed)
            rounds.append(Round(len(rounds), "adversarial-probe", widened.total,
                                widened.divergent, widened.equivalence_rate,
                                dict(widened.classes),
                                note=f"{len(proposed)} proposed inputs added"))
            if widened.divergent:
                evidence_log.append(_evidence(widened))
                observed_classes.update(widened.classes)
            best = widened   # the wider suite is now the standard to beat

    # --- repair loop -------------------------------------------------------
    stalled = 0
    for n in range(1, max_rounds + 1):
        if best.infra_error or best.divergent == 0:
            break
        if stalled >= 2:
            rounds.append(Round(len(rounds), "stop", best.total, best.divergent,
                                best.equivalence_rate, dict(best.classes),
                                accepted=False,
                                note="halted: two rounds with no measured gain"))
            break
        step += 1
        r = client.complete(
            REPAIR_SYSTEM,
            [{"role": "user", "content": REPAIR_USER.format(
                source=source, candidate=best_js, total=best.total,
                divergent=best.divergent, evidence=_evidence(best))}],
            tag=f"repair:{task_id}:r{n}")
        _step(trace, step, "repairer", f"repair-round-{n}", r,
              note=f"{best.divergent} divergent cases shown")

        cand_js = extract_code(r.text, "javascript")
        if not cand_js.strip():
            rounds.append(Round(len(rounds), f"repair-{n}", accepted=False,
                                note="empty response"))
            continue

        js_path.write_text(cand_js, encoding="utf-8")
        cand = probe(py_path, js_path, active, seed=seed)
        if cand.divergent:
            observed_classes.update(cand.classes)

        # Accept only on measured improvement. The model is frequently
        # confident about a rewrite that trades one bug for two.
        improved = (not cand.infra_error) and cand.equal > best.equal
        rounds.append(Round(len(rounds), f"repair-{n}", cand.total, cand.divergent,
                            cand.equivalence_rate, dict(cand.classes),
                            accepted=improved,
                            note="" if improved else "rejected: no measured gain"))
        if improved:
            best, best_js, stalled = cand, cand_js, 0
        else:
            stalled += 1
            js_path.write_text(best_js, encoding="utf-8")   # roll back

    # --- librarian ---------------------------------------------------------
    learned: list[str] = []
    if memory.enabled and evidence_log:
        seen = sorted(observed_classes)
        step += 1
        r = client.complete(
            LESSON_SYSTEM.format(n=3),
            [{"role": "user", "content": LESSON_USER.format(
                evidence="\n\n".join(evidence_log[:3]) +
                f"\n\nDivergence classes actually observed: {', '.join(seen)}."
                f"\nWrite lessons only about these. Do not add general advice "
                f"about behaviour that was not observed here.")}],
            max_tokens=1500, tag=f"lesson:{task_id}")
        _step(trace, step, "librarian", "extract-lessons", r)
        try:
            parsed = json.loads(extract_code(r.text, "json"))
            if isinstance(parsed, list):
                learned = memory.add([str(x) for x in parsed], task_id)
        except (json.JSONDecodeError, IndexError):
            pass

    return AdvancedResult(
        task_id=task_id or spec.fn, final_js=best_js, best=best, rounds=rounds,
        lessons=learned, trace=trace,
        cost_usd=round(client.ledger.cost_usd - cost0, 5))
