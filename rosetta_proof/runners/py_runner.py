"""Standalone Python execution runner.

Runs inside a throwaway subprocess. Deliberately self-contained: it imports
nothing from rosetta_proof so that it can be executed with an arbitrary cwd
and a minimal interpreter. The encoding below is mirrored, tag for tag, by
runners/js_runner.mjs -- keep the two in sync.

Protocol:
    stdin  <- JSON {"module_path", "fn", "cases": [[arg, ...], ...],
                    "out_path", "timeout_s", "mem_mb"}
    file   -> JSON [{"ok": true, "value": <tagged>} | {"ok": false, "error": {...}}, ...]

Results go to a file rather than stdout so that a candidate module printing
to stdout cannot corrupt the transcript.
"""

import base64
import io
import json
import math
import os
import struct
import sys
import contextlib

TAG = "$"


def _f64_bits(x):
    """Exact IEEE-754 double as 16 hex chars. NaN is canonicalised so that
    payload bits (which differ across engines) never register as divergence."""
    if math.isnan(x):
        return "7ff8000000000000"
    return struct.pack(">d", x).hex()


def encode(v, _depth=0):
    if _depth > 64:
        raise ValueError("value nested too deeply to encode")
    if v is None:
        return None
    if v is True or v is False:
        return v
    if isinstance(v, int):
        # bool is handled above; Python ints are unbounded so carry them as text.
        return {TAG: "int", "v": str(v)}
    if isinstance(v, float):
        return {TAG: "f64", "v": _f64_bits(v)}
    if isinstance(v, str):
        return v
    if isinstance(v, bytes):
        return {TAG: "bytes", "v": base64.b64encode(v).decode("ascii")}
    if isinstance(v, list):
        return {TAG: "list", "v": [encode(x, _depth + 1) for x in v]}
    if isinstance(v, tuple):
        return {TAG: "tuple", "v": [encode(x, _depth + 1) for x in v]}
    if isinstance(v, (set, frozenset)):
        # Order is meaningless; the comparator sorts canonically.
        return {TAG: "set", "v": [encode(x, _depth + 1) for x in v]}
    if isinstance(v, dict):
        return {TAG: "dict", "v": [[encode(k, _depth + 1), encode(x, _depth + 1)]
                                   for k, x in v.items()]}
    return {TAG: "opaque", "v": type(v).__name__, "repr": repr(v)[:200]}


def decode(v, _depth=0):
    if not isinstance(v, dict):
        return v  # null, bool, str pass through untouched
    tag = v.get(TAG)
    if tag is None:
        return v
    if tag == "int":
        return int(v["v"])
    if tag == "f64":
        return struct.unpack(">d", bytes.fromhex(v["v"]))[0]
    if tag == "bytes":
        return base64.b64decode(v["v"])
    if tag == "list":
        return [decode(x, _depth + 1) for x in v["v"]]
    if tag == "tuple":
        return tuple(decode(x, _depth + 1) for x in v["v"])
    if tag == "set":
        return set(decode(x, _depth + 1) for x in v["v"])
    if tag == "dict":
        return {decode(k, _depth + 1): decode(x, _depth + 1) for k, x in v["v"]}
    if tag == "undef":
        return None
    raise ValueError("unknown wire tag: %r" % (tag,))


def _apply_limits(timeout_s, mem_mb):
    try:
        import resource
        if mem_mb:
            soft = mem_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (soft, soft))
        if timeout_s:
            cpu = max(1, int(timeout_s) + 1)
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    except Exception:
        pass  # best effort; the parent also enforces a wall-clock timeout


def main():
    payload = json.load(sys.stdin)
    _apply_limits(payload.get("timeout_s"), payload.get("mem_mb"))

    results = []
    sink = io.StringIO()
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("rp_candidate", payload["module_path"])
        mod = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            spec.loader.exec_module(mod)
            fn = getattr(mod, payload["fn"])
    except BaseException as e:
        # Import-time failure applies to every case.
        err = {"ok": False, "error": {"type": type(e).__name__,
                                      "message": str(e)[:500], "phase": "import"}}
        results = [dict(err) for _ in payload["cases"]]
        _write(payload["out_path"], results)
        return

    for args in payload["cases"]:
        try:
            decoded = [decode(a) for a in args]
        except Exception as e:
            results.append({"ok": False, "error": {"type": "WireDecodeError",
                                                   "message": str(e)[:500], "phase": "decode"}})
            continue
        try:
            with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
                value = fn(*decoded)
            results.append({"ok": True, "value": encode(value)})
        except RecursionError as e:
            results.append({"ok": False, "error": {"type": "RecursionError",
                                                   "message": str(e)[:500], "phase": "call"}})
        except Exception as e:
            results.append({"ok": False, "error": {"type": type(e).__name__,
                                                   "message": str(e)[:500], "phase": "call"}})

    _write(payload["out_path"], results)


def _write(path, results):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(results, fh)


if __name__ == "__main__":
    main()
