"""Model access with an on-disk response cache.

Three backends behind one interface:

  live    call the API and cache the result
  auto    serve from cache, call the API only on a miss   (default)
  replay  serve from cache, raise on a miss -- no key, no spend

`replay` is the important one. Every response this project ever used is
committed under traces/cache/, so a judge clones the repo and reproduces the
exact numbers with no API key and no cost. It also means development iteration
is free after the first pass, which is what keeps this project inside a $5
budget.

The cache key covers everything that could change a response (model, effort,
system prompt, messages, max_tokens), so a genuine prompt change misses the
cache and gets billed -- the cache can go stale in storage, never in meaning.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL = "claude-opus-5"
CACHE_DIR = Path(__file__).resolve().parents[1] / "traces" / "cache"

# USD per million tokens. Cached from the Anthropic pricing reference,
# 2026-06-24; see docs/reproduction.md for how to re-check.
PRICING = {
    "claude-opus-5":   {"in": 5.00, "out": 25.00},
    "claude-fable-5":  {"in": 10.00, "out": 50.00},
    "claude-sonnet-5": {"in": 2.00, "out": 10.00},
    "claude-haiku-4-5": {"in": 1.00, "out": 5.00},
}


@dataclass
class Response:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cached: bool = False
    latency_s: float = 0.0
    stop_reason: str = "end_turn"
    model: str = DEFAULT_MODEL
    retried: bool = False

    @property
    def truncated(self) -> bool:
        return self.stop_reason == "max_tokens"

    @property
    def cost_usd(self) -> float:
        if self.cached:
            return 0.0
        p = PRICING.get(self.model, PRICING[DEFAULT_MODEL])
        return (self.input_tokens * p["in"] + self.output_tokens * p["out"]) / 1_000_000


@dataclass
class Ledger:
    """Running tally, so the metrics table reports real cost, not an estimate."""
    calls: int = 0
    cache_hits: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    latency_s: float = 0.0

    def add(self, r: Response) -> Response:
        self.calls += 1
        self.latency_s += r.latency_s
        if r.cached:
            self.cache_hits += 1
        else:
            self.input_tokens += r.input_tokens
            self.output_tokens += r.output_tokens
            self.cost_usd += r.cost_usd
        return r

    def summary(self) -> str:
        return (f"{self.calls} calls ({self.cache_hits} cached), "
                f"{self.input_tokens:,} in / {self.output_tokens:,} out, "
                f"${self.cost_usd:.4f}, {self.latency_s:.1f}s")


class CacheMiss(RuntimeError):
    pass


class ModelClient:
    def __init__(self, model: str = DEFAULT_MODEL, mode: str = "auto",
                 effort: str = "medium", cache_dir: Path = CACHE_DIR,
                 ledger: Ledger | None = None):
        if mode not in ("live", "auto", "replay", "manual"):
            raise ValueError(f"unknown mode {mode!r}")
        self.model = model
        self.mode = mode
        self.effort = effort
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ledger = ledger if ledger is not None else Ledger()
        self._client = None

    # --- cache -----------------------------------------------------------

    def _key(self, system: str, messages: list, max_tokens: int) -> str:
        blob = json.dumps({"model": self.model, "effort": self.effort,
                           "system": system, "messages": messages,
                           "max_tokens": max_tokens},
                          sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]

    def _load(self, key: str) -> Response | None:
        p = self.cache_dir / f"{key}.json"
        if not p.exists():
            return None
        d = json.loads(p.read_text(encoding="utf-8"))
        r = d["response"]
        return Response(text=r["text"], input_tokens=r.get("input_tokens", 0),
                        output_tokens=r.get("output_tokens", 0), cached=True,
                        latency_s=r.get("latency_s", 0.0),
                        stop_reason=r.get("stop_reason", "end_turn"),
                        model=d.get("model", self.model),
                        retried=r.get("retried", False))

    def _store(self, key: str, system: str, messages: list, max_tokens: int,
               tag: str, r: Response) -> None:
        # The full request is stored alongside the response: this file is both
        # the cache entry and the agent trajectory record (deliverable #4).
        (self.cache_dir / f"{key}.json").write_text(json.dumps({
            "key": key, "tag": tag, "model": self.model, "effort": self.effort,
            "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "request": {"system": system, "messages": messages, "max_tokens": max_tokens},
            "response": {"text": r.text, "input_tokens": r.input_tokens,
                         "output_tokens": r.output_tokens,
                         "latency_s": round(r.latency_s, 3),
                         "stop_reason": r.stop_reason, "retried": r.retried},
        }, indent=2, ensure_ascii=False), encoding="utf-8")

    # --- the call --------------------------------------------------------

    def complete(self, system: str, messages: list, *, max_tokens: int = 8000,
                 tag: str = "") -> Response:
        key = self._key(system, messages, max_tokens)

        if self.mode != "live":
            hit = self._load(key)
            # A cached truncation is a cached mistake. Serving it back would
            # make the bug permanent; re-record it instead when we are able.
            if hit is not None and hit.truncated and self.mode == "auto":
                hit = None
            if hit is not None:
                return self.ledger.add(hit)
            if self.mode in ("replay", "manual"):
                raise CacheMiss(
                    f"no cached response for {tag or key} in {self.mode} mode.\n"
                    f"  key: {key}\n"
                    f"  Run with --mode live (needs ANTHROPIC_API_KEY) to record it.")

        r = self._call_api(system, messages, max_tokens)

        # A response cut off at max_tokens is not an answer -- it is half an
        # answer that happens to parse as a file. Written to disk it scores as
        # a failed translation, which is a lie about the model's output. Retry
        # once with a larger budget; the retry is stored under the original key
        # so replay reproduces the response that was actually used.
        if r.stop_reason == "max_tokens":
            self.ledger.add(r)          # the wasted call still cost money
            r = self._call_api(system, messages, max_tokens * 2)
            r.retried = True

        self._store(key, system, messages, max_tokens, tag, r)
        return self.ledger.add(r)

    def _call_api(self, system: str, messages: list, max_tokens: int) -> Response:
        if self._client is None:
            try:
                import anthropic
            except ImportError as e:
                raise RuntimeError("pip install anthropic") from e
            if not os.environ.get("ANTHROPIC_API_KEY"):
                raise RuntimeError(
                    "ANTHROPIC_API_KEY is not set. Either export it, or run in "
                    "--mode replay to use the committed response cache.")
            # Identity-linked keys belong to an identity that may span several
            # workspaces, so every request has to name the one it acts in.
            # Ordinary org keys ignore the header, so sending it is harmless.
            headers = {}
            workspace = os.environ.get("ANTHROPIC_WORKSPACE_ID")
            if workspace:
                headers["anthropic-workspace-id"] = workspace
            self._client = anthropic.Anthropic(default_headers=headers or None)

        started = time.perf_counter()
        try:
            return self._request(system, messages, max_tokens, started)
        except Exception as e:
            if "anthropic-workspace-id" in str(e):
                raise RuntimeError(
                    "This API key is identity-linked and must name a workspace.\n"
                    "  Find the id at console.anthropic.com -> Settings -> Workspaces\n"
                    "  then: export ANTHROPIC_WORKSPACE_ID=wrkspc_...") from e
            raise

    def _request(self, system: str, messages: list, max_tokens: int,
                 started: float) -> Response:
        # Server-side refusal fallback is on by default per Anthropic guidance
        # for Opus 5. Harmless here -- translating arithmetic never trips a
        # safety classifier -- but it keeps a long unattended run from dying.
        msg = self._client.beta.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            thinking={"type": "adaptive"},
            output_config={"effort": self.effort},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        latency = time.perf_counter() - started
        if msg.stop_reason == "refusal":
            raise RuntimeError(f"model refused: {getattr(msg, 'stop_details', None)}")

        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        return Response(text=text, input_tokens=msg.usage.input_tokens,
                        output_tokens=msg.usage.output_tokens, cached=False,
                        latency_s=latency, stop_reason=msg.stop_reason,
                        model=self.model)


def extract_code(text: str, lang: str = "javascript") -> str:
    """Pull the first fenced code block out of a response.

    Models wrap code in fences with varying tags, and occasionally add prose
    after the block. Falling back to the raw text keeps a well-behaved bare
    response working instead of yielding an empty file.
    """
    fence = "```"
    if fence not in text:
        return text.strip()
    parts = text.split(fence)
    for i in range(1, len(parts), 2):
        block = parts[i]
        first, _, rest = block.partition("\n")
        if first.strip().lower() in ("", lang, "js", "javascript", "mjs", "python", "py"):
            return rest.strip()
    _, _, rest = parts[1].partition("\n")
    return rest.strip()
