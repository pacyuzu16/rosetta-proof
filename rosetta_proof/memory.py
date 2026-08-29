"""The learned pitfall library.

Starts empty. After each task, the agent is shown the divergences it actually
hit and asked what generalises; those lessons carry into later translations.
Nothing here is pre-authored -- the whole point of the ablation is that the
`--no-memory` arm runs the identical pipeline with this switched off, so any
difference in the numbers is attributable to what was learned.

Because lessons accumulate in task order, the corpus order is fixed and
recorded. A different order would produce a different library; that is a real
property of the method and is reported rather than hidden.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PitfallMemory:
    lessons: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)   # task each lesson came from
    enabled: bool = True
    cap: int = 24

    def add(self, new: list[str], task_id: str) -> list[str]:
        """Add lessons, skipping near-duplicates. Returns what was actually kept."""
        kept = []
        for lesson in new:
            lesson = (lesson or "").strip()
            if not lesson or len(lesson) < 20:
                continue
            if any(_similar(lesson, existing) for existing in self.lessons):
                continue
            self.lessons.append(lesson)
            self.sources.append(task_id)
            kept.append(lesson)
        # Keep the library small enough to stay in context and stay readable.
        if len(self.lessons) > self.cap:
            self.lessons = self.lessons[-self.cap:]
            self.sources = self.sources[-self.cap:]
        return kept

    def render(self) -> str:
        if not self.enabled or not self.lessons:
            return ""
        return "\n".join(f"{i}. {t}" for i, t in enumerate(self.lessons, 1))

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps(
            {"lessons": self.lessons, "sources": self.sources}, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "PitfallMemory":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(lessons=d["lessons"], sources=d.get("sources", []))


def _similar(a: str, b: str) -> bool:
    """Cheap token-overlap check -- enough to stop the library filling with
    twelve rewordings of the sort() trap."""
    ta = {w for w in a.lower().split() if len(w) > 3}
    tb = {w for w in b.lower().split() if len(w) > 3}
    if not ta or not tb:
        return False
    return len(ta & tb) / min(len(ta), len(tb)) > 0.65
