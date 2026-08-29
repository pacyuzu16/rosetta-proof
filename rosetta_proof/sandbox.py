"""Executes candidate code in throwaway subprocesses.

Nothing here trusts the code it runs. Every execution gets a fresh process, a
wall-clock timeout, a memory ceiling and a scratch directory that is deleted
afterwards. Cases are batched into a single process launch because interpreter
startup dominates runtime otherwise (~40ms Python, ~90ms Node per launch).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

RUNNERS = Path(__file__).parent / "runners"
PY_RUNNER = RUNNERS / "py_runner.py"
JS_RUNNER = RUNNERS / "js_runner.mjs"

DEFAULT_TIMEOUT_S = 10.0
DEFAULT_MEM_MB = 512


@dataclass
class BatchResult:
    """Outcome of running one implementation over a batch of cases."""
    results: list          # per-case {"ok": bool, ...}
    wall_s: float
    infra_error: str | None = None   # harness failed, distinct from candidate failing
    stderr: str = ""

    @property
    def usable(self) -> bool:
        return self.infra_error is None


def _timeout_batch(n: int, reason: str) -> list:
    return [{"ok": False, "error": {"type": "Timeout", "message": reason, "phase": "call"}}
            for _ in range(n)]


def _run(cmd: list[str], payload: dict, out_path: Path, n_cases: int,
         timeout_s: float, cwd: Path) -> BatchResult:
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=timeout_s,
            cwd=str(cwd),
            env={**os.environ, "PYTHONHASHSEED": "0", "NODE_OPTIONS": "",
                 "PYTHONDONTWRITEBYTECODE": "1"},
        )
    except subprocess.TimeoutExpired:
        wall = time.perf_counter() - started
        return BatchResult(_timeout_batch(n_cases, f"batch exceeded {timeout_s}s"), wall)
    except FileNotFoundError as e:
        return BatchResult([], time.perf_counter() - started, infra_error=f"runtime missing: {e}")

    wall = time.perf_counter() - started

    if not out_path.exists():
        # The process died hard (segfault, OOM kill, RLIMIT_CPU) before writing.
        detail = (proc.stderr or proc.stdout or "").strip()[:500]
        return BatchResult(
            _timeout_batch(n_cases, f"process exited {proc.returncode} without output: {detail}"),
            wall, stderr=detail)

    try:
        results = json.loads(out_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return BatchResult([], wall, infra_error=f"unparseable runner output: {e}")

    if len(results) != n_cases:
        # Partial output: pad so downstream indexing stays aligned with cases.
        results = results + _timeout_batch(n_cases - len(results), "runner produced no result")

    return BatchResult(results, wall, stderr=(proc.stderr or "").strip()[:500])


def run_python(module_path: Path, fn: str, cases: list, *,
               timeout_s: float = DEFAULT_TIMEOUT_S,
               mem_mb: int = DEFAULT_MEM_MB) -> BatchResult:
    module_path = Path(module_path).resolve()   # runners execute in a temp cwd
    work = Path(tempfile.mkdtemp(prefix="rp_py_"))
    try:
        out_path = work / "out.json"
        payload = {"module_path": str(module_path), "fn": fn, "cases": cases,
                   "out_path": str(out_path), "timeout_s": timeout_s, "mem_mb": mem_mb}
        return _run([sys.executable, "-S", "-B", str(PY_RUNNER)], payload,
                    out_path, len(cases), timeout_s, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_node(module_path: Path, fn: str, cases: list, *,
             timeout_s: float = DEFAULT_TIMEOUT_S,
             mem_mb: int = DEFAULT_MEM_MB,
             int_policy: str = "number") -> BatchResult:
    module_path = Path(module_path).resolve()   # runners execute in a temp cwd
    work = Path(tempfile.mkdtemp(prefix="rp_js_"))
    try:
        out_path = work / "out.json"
        payload = {"module_path": str(module_path), "fn": fn, "cases": cases,
                   "out_path": str(out_path), "int_policy": int_policy}
        cmd = ["node", f"--max-old-space-size={mem_mb}", "--stack-size=4000",
               str(JS_RUNNER)]
        return _run(cmd, payload, out_path, len(cases), timeout_s, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
