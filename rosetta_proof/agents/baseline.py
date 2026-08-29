"""Baseline arm: one direct prompt with basic instructions.

This is the comparison the PDF asks for -- "a reasonable basic way to handle
the task before using your solution". It is what a competent engineer actually
types when they want a file translated, so it is a fair opponent, not a
strawman. It gets the same model, the same corpus and the same evaluation as
the advanced arm; the only thing it lacks is the verification loop.
"""

from __future__ import annotations

from ..model import ModelClient, extract_code
from ..prompts import BASELINE_SYSTEM, BASELINE_USER


def translate_baseline(client: ModelClient, source: str, task_id: str = "") -> tuple[str, list]:
    r = client.complete(
        BASELINE_SYSTEM,
        [{"role": "user", "content": BASELINE_USER.format(source=source)}],
        tag=f"baseline:{task_id}",
    )
    trace = [{
        "step": 1, "agent": "baseline-translator", "action": "translate",
        "input_summary": f"{len(source)} chars of Python",
        "output_summary": f"{len(r.text)} chars of response",
        "tokens": {"in": r.input_tokens, "out": r.output_tokens},
        "cached": r.cached, "cost_usd": round(r.cost_usd, 5),
    }]
    return extract_code(r.text, "javascript"), trace
