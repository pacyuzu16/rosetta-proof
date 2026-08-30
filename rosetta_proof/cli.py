"""Command line entry point.

    python -m rosetta_proof.cli demo                  # deterministic, no LLM, no key
    python -m rosetta_proof.cli eval --mode replay    # reproduce committed results, $0
    python -m rosetta_proof.cli eval --mode live      # record a fresh run (needs a key)
    python -m rosetta_proof.cli eval --no-memory      # ablation arm

Fairness of the comparison, stated plainly because it is the thing most worth
attacking in this project:

  * Both arms get the same model, the same corpus and the same evaluation
    suite. The only difference is the verification loop.
  * The advanced arm repairs against a DEVELOPMENT suite (seed 7) plus inputs
    its adversary proposed. It is scored on an EVALUATION suite (seed 1234)
    whose randomised cases it never saw, and the adversary's own proposals are
    deliberately excluded from scoring.
  * The deterministic landmine cases appear in both suites by construction.
    Withholding them would not make the evaluation more honest, only weaker --
    they are the boundaries the whole exercise is about. So the holdout covers
    the randomised portion, and this paragraph exists so nobody has to guess.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

from .agents.advanced import translate_advanced
from .agents.baseline import translate_baseline
from .corpus.manifest import BY_ID, TASKS, source_of, task_path
from .memory import PitfallMemory
from .model import CacheMiss, Ledger, ModelClient
from .probe import probe

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".rp_work"
RESULTS = ROOT / "results"

DEV_SEED = 7
EVAL_SEED = 1234

_REPLAY_HINT = """
To reproduce the reported result without an API key, use:

    python3 -m rosetta_proof.cli rescore

That re-executes all 1,560 cases against the committed translations and
regenerates the full metrics table offline.

Replaying the *agent loop* additionally needs cache entries recorded against
the current divergence classifier. Some were invalidated by the Stage 10 fix
(see CHANGELOG), which changed how a divergence is described and therefore
what the repair agent was shown. The cache is keyed on the exact request, so
it goes stale in storage rather than silently serving the wrong thing."""


def _fmt_pct(x: float) -> str:
    return f"{x*100:.1f}%"


def cmd_demo(args) -> int:
    import subprocess
    return subprocess.call([sys.executable, str(ROOT / "tests" / "demo_classics.py")])


def _run_label(args) -> str:
    if getattr(args, "no_memory", False):
        return "nomemory"
    if getattr(args, "no_adversary", False):
        return "noadversary"
    rounds = getattr(args, "max_rounds", 4)
    if rounds != 4:
        return f"rounds{rounds}"
    return "main"


def cmd_trace(args) -> int:
    """Render one task's agent trajectory as readable Markdown.

    The raw record is traces/cache/*.json -- one file per model call, holding
    the full request and response. That is complete but unreadable, so this
    renders the loop as a narrative: what each agent was told, what it
    produced, what the probe answered back, and what that changed.
    """
    import glob

    tid = args.task
    entries = []
    for f in glob.glob(str(ROOT / "traces" / "cache" / "*.json")):
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        parts = d["tag"].split(":")
        if len(parts) > 1 and parts[1] == tid:
            entries.append(d)
    if not entries:
        print(f"no cached calls tagged for task {tid!r}")
        return 2

    order = {"baseline": 0, "translate": 1, "adversary": 2, "repair": 3, "lesson": 4}
    entries.sort(key=lambda d: (order.get(d["tag"].split(":")[0], 9), d["tag"]))

    run = json.loads((RESULTS / "run.json").read_text(encoding="utf-8"))
    task = next((t for t in run["tasks"] if t["task"] == tid), None)

    out = [f"# Agent trajectory — `{tid}`", ""]
    if task:
        out += [f"**{task['domain']} · {task['difficulty']}**", "",
                f"> {task['why_hard']}", "",
                f"Baseline scored **{task['baseline']['equivalence_rate']:.1%}**, "
                f"the agent **{task['advanced']['equivalence_rate']:.1%}**.", "",
                "## Round-by-round outcome", "",
                "| # | action | cases | divergent | equivalence | accepted | note |",
                "|---|---|---|---|---|---|---|"]
        for r in task["rounds"]:
            out.append(f"| {r['n']} | {r['action']} | {r['total']} | {r['divergent']} | "
                       f"{r['equivalence_rate']:.1%} | {r['accepted']} | {r['note'] or ''} |")
        out.append("")

    out += ["## Every model call, in order", "",
            "_The response cache holds calls from every arm that ran, so both "
            "the memory-enabled and ablation variants of a translation appear "
            "here. The `mem=` suffix on a tag distinguishes them._", ""]
    for i, d in enumerate(entries, 1):
        role = d["tag"].split(":")[0]
        req, res = d["request"], d["response"]
        out += [f"### {i}. `{role}` — tag `{d['tag']}`", "",
                f"*{res['input_tokens']} in / {res['output_tokens']} out · "
                f"{res['latency_s']}s · stop `{res['stop_reason']}`*", "",
                "<details><summary>Instructions given to this agent</summary>", "",
                "```", req["system"].strip()[:2000], "```", "", "</details>", "",
                "<details><summary>What it was shown</summary>", "",
                "```", req["messages"][0]["content"].strip()[:3000], "```", "",
                "</details>", "", "**It produced:**", "",
                "```javascript", res["text"].strip()[:2500], "```", ""]

    dest = ROOT / "traces" / f"walkthrough_{tid}.md"
    dest.write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {dest.relative_to(ROOT)}  ({len(entries)} model calls)")
    return 0


def cmd_rescore(args) -> int:
    """Re-measure translations already on disk, without calling any model.

    Used when the *verifier* changes rather than the agent. The translations
    are fixed artifacts; re-scoring them is honest and costs nothing, and it
    keeps a measurement fix from silently rewriting what the agent did.
    """
    tasks = TASKS if not args.tasks else [BY_ID[t] for t in args.tasks.split(",")]
    rows = []
    for t in tasks:
        spec, tid = t["spec"], t["id"]
        py = task_path(tid)
        entry = {"task": tid, "difficulty": t["difficulty"], "domain": t["domain"],
                 "why_hard": t["why_hard"], "rounds": [], "lessons_learned": [],
                 "baseline_wall_s": 0.0, "advanced_wall_s": 0.0, "advanced_cost_usd": 0.0}
        base = RESULTS / "translations"
        if args.label != "main":
            base = base / args.label
        for arm in ("baseline", "advanced"):
            js = base / arm / f"{tid}.mjs"
            if not js.exists():
                print(f"  missing {js}"); return 2
            entry[arm] = probe(py, js, spec, seed=EVAL_SEED).to_dict()
        rows.append(entry)
        b, a = entry["baseline"], entry["advanced"]
        print(f"  {tid:<19}{b['equivalence_rate']*100:>6.1f}% -> {a['equivalence_rate']*100:>6.1f}%"
              f"   (boundary: {b['boundary']}/{a['boundary']})")

    class _Offline:
        ledger = Ledger()
    memory = PitfallMemory(enabled=not args.no_memory)
    try:
        memory = PitfallMemory.load(RESULTS / "learned_pitfalls.json")
    except Exception:
        pass
    _report(rows, _Offline(), memory, time.time(), args)
    return 0


def cmd_eval(args) -> int:
    tasks = TASKS if not args.tasks else [BY_ID[t] for t in args.tasks.split(",")]
    client = ModelClient(model=args.model, mode=args.mode, effort=args.effort)
    memory = PitfallMemory(enabled=not args.no_memory)

    # Each arm writes to its own directory. Sharing one directory let an
    # ablation overwrite the main run's artifacts, and a run killed mid-write
    # left a truncated module behind -- which re-scoring then reported as a
    # failed translation. The harness was corrupting its own evidence.
    label = _run_label(args)
    out_dir = RESULTS / "translations" if label == "main" else RESULTS / "translations" / label
    for sub in ("baseline", "advanced"):
        (WORK / label / sub).mkdir(parents=True, exist_ok=True)
        (out_dir / sub).mkdir(parents=True, exist_ok=True)

    rows, traces = [], {}
    started = time.time()

    for t in tasks:
        spec, tid = t["spec"], t["id"]
        source, py = source_of(tid), task_path(tid)
        sys.stdout.write(f"  {tid:<19} ")
        sys.stdout.flush()
        t0 = time.time()

        # --- baseline arm --------------------------------------------------
        try:
            b_js, b_trace = translate_baseline(client, source, tid)
        except CacheMiss as e:
            print(f"\n{e}\n{_REPLAY_HINT}")
            return 2
        b_path = WORK / label / "baseline" / f"{tid}.mjs"
        b_path.write_text(b_js, encoding="utf-8")
        b_report = probe(py, b_path, spec, seed=EVAL_SEED)
        b_time = time.time() - t0

        # --- advanced arm --------------------------------------------------
        t1 = time.time()
        try:
            adv = translate_advanced(client, source, spec, py, WORK / label / "advanced",
                                     memory, task_id=tid, max_rounds=args.max_rounds,
                                     seed=DEV_SEED, use_adversary=not args.no_adversary)
        except CacheMiss as e:
            print(f"\n{e}\n{_REPLAY_HINT}")
            return 2
        a_path = WORK / label / "advanced" / f"{tid}.mjs"
        a_report = probe(py, a_path, spec, seed=EVAL_SEED)
        a_time = time.time() - t1

        # Write atomically: a run killed mid-write must not leave a half file
        # that later re-scores as a broken translation.
        for sub, js in (("baseline", b_js), ("advanced", adv.final_js)):
            dest = out_dir / sub / f"{tid}.mjs"
            tmp = dest.with_suffix(".mjs.partial")
            tmp.write_text(js, encoding="utf-8")
            tmp.replace(dest)

        rows.append({
            "task": tid, "difficulty": t["difficulty"], "domain": t["domain"],
            "why_hard": t["why_hard"],
            "baseline": b_report.to_dict(), "advanced": a_report.to_dict(),
            "rounds": [dataclasses.asdict(r) for r in adv.rounds],
            "lessons_learned": adv.lessons,
            "baseline_wall_s": round(b_time, 1), "advanced_wall_s": round(a_time, 1),
            "advanced_cost_usd": adv.cost_usd,
        })
        traces[tid] = {"baseline": b_trace, "advanced": adv.trace}

        d = a_report.equivalence_rate - b_report.equivalence_rate
        print(f"{_fmt_pct(b_report.equivalence_rate):>7} -> "
              f"{_fmt_pct(a_report.equivalence_rate):>7}  "
              f"({d*100:+.1f}pp, {len(adv.rounds)} rounds)")

    _report(rows, client, memory, started, args)

    # Same lesson as the translations directory: every run gets its own
    # artifact paths. An ablation silently overwriting the main run's learned
    # library or trajectories is the Stage 13 bug wearing a different hat.
    suffix = "" if label == "main" else f"_{label}"
    (RESULTS / f"traces{suffix}.json").write_text(
        json.dumps(traces, indent=2), encoding="utf-8")
    if memory.enabled:
        memory.save(RESULTS / f"learned_pitfalls{suffix}.json")
    return 0


def _agg(rows, arm, field):
    return sum(r[arm][field] for r in rows)


def _report(rows, client, memory, started, args) -> None:
    b_eq, a_eq = _agg(rows, "baseline", "equal"), _agg(rows, "advanced", "equal")
    b_tot = _agg(rows, "baseline", "total") or 1
    a_tot = _agg(rows, "advanced", "total") or 1
    b_si, a_si = _agg(rows, "baseline", "silent"), _agg(rows, "advanced", "silent")
    # A task whose module never loaded has divergent == 0 because nothing ran.
    # Counting that as "fully equivalent" reported slugify's total failure as a
    # clean pass. Unrunnable is a total failure, and it gets its own row rather
    # than being folded into either success or divergence.
    def clean(arm):
        return sum(1 for r in rows
                   if r[arm]["divergent"] == 0 and not r[arm]["infra_error"])

    def broken(arm):
        return sum(1 for r in rows if r[arm]["infra_error"])

    b_clean, a_clean = clean("baseline"), clean("advanced")
    b_broke, a_broke = broken("baseline"), broken("advanced")
    n = len(rows)

    print("\n" + "=" * 74)
    print(f"{'METRIC':<34}{'BASELINE':>12}{'AGENT':>12}{'CHANGE':>14}")
    print("-" * 74)

    def row(label, b, a, fmt="pct"):
        if fmt == "pct":
            print(f"{label:<34}{_fmt_pct(b):>12}{_fmt_pct(a):>12}"
                  f"{(a-b)*100:>+13.1f}pp")
        else:
            print(f"{label:<34}{b:>12}{a:>12}{'':>14}")

    b_bd, a_bd = _agg(rows, "baseline", "boundary"), _agg(rows, "advanced", "boundary")
    row("Semantic equivalence rate", b_eq / b_tot, a_eq / a_tot)
    row("  ...excluding lossy boundary", (b_eq + b_bd) / b_tot, (a_eq + a_bd) / a_tot)
    row("Silent divergence rate", b_si / b_tot, a_si / a_tot)
    print(f"{'Tasks fully equivalent':<34}{f'{b_clean}/{n}':>12}{f'{a_clean}/{n}':>12}"
          f"{a_clean-b_clean:>+14}")
    print(f"{'Tasks that would not run':<34}{f'{b_broke}/{n}':>12}{f'{a_broke}/{n}':>12}"
          f"{a_broke-b_broke:>+14}")
    bt = sum(r["baseline_wall_s"] for r in rows) / n
    at = sum(r["advanced_wall_s"] for r in rows) / n
    print(f"{'Wall time per task':<34}{f'{bt:.1f}s':>12}{f'{at:.1f}s':>12}{'':>14}")
    print("-" * 74)
    print(f"{'Model':<34}{args.model:>36}")
    print(f"{'Learned pitfalls':<34}{len(memory.lessons):>36}")
    print(f"{'API':<34}{client.ledger.summary():>36}")
    print(f"{'Total wall time':<34}{f'{time.time()-started:.0f}s':>36}")
    print("=" * 74)

    out = Path(args.out) if args.out else RESULTS / (
        "run_nomemory.json" if args.no_memory else "run.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "config": {"model": args.model, "mode": args.mode, "effort": args.effort,
                   "memory": memory.enabled, "adversary": not args.no_adversary,
                   "max_rounds": args.max_rounds,
                   "dev_seed": DEV_SEED, "eval_seed": EVAL_SEED},
        "totals": {
            "baseline_equivalence": b_eq / b_tot, "advanced_equivalence": a_eq / a_tot,
            "baseline_silent": b_si / b_tot, "advanced_silent": a_si / a_tot,
            "baseline_clean_tasks": b_clean, "advanced_clean_tasks": a_clean,
            "baseline_unrunnable": b_broke, "advanced_unrunnable": a_broke,
            "baseline_boundary": b_bd, "advanced_boundary": a_bd,
            "cases": b_tot, "api": dataclasses.asdict(client.ledger),
        },
        "learned_pitfalls": memory.lessons,
        "tasks": rows,
    }, indent=2), encoding="utf-8")
    try:
        shown = out.resolve().relative_to(ROOT)
    except ValueError:
        shown = out
    print(f"\nwrote {shown}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rosetta_proof")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("demo", help="deterministic divergence demo, no LLM").set_defaults(fn=cmd_demo)

    e = sub.add_parser("eval", help="run both arms over the corpus")
    e.add_argument("--mode", default="auto", choices=["auto", "live", "replay"])
    e.add_argument("--model", default="claude-opus-5")
    e.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    e.add_argument("--max-rounds", type=int, default=4)
    e.add_argument("--no-memory", action="store_true", help="ablation: disable learned pitfalls")
    e.add_argument("--no-adversary", action="store_true", help="ablation: disable proposed inputs")
    e.add_argument("--tasks", default="", help="comma separated task ids")
    e.add_argument("--out", default="")
    e.set_defaults(fn=cmd_eval)

    tr = sub.add_parser("trace", help="render one task's trajectory as Markdown")
    tr.add_argument("--task", required=True)
    tr.set_defaults(fn=cmd_trace)

    rs = sub.add_parser("rescore", help="re-measure saved translations, no model calls")
    rs.add_argument("--tasks", default="")
    rs.add_argument("--out", default="results/rescored.json")
    rs.add_argument("--model", default="(none)")
    rs.add_argument("--mode", default="rescore")
    rs.add_argument("--effort", default="-")
    rs.add_argument("--max-rounds", type=int, default=0)
    rs.add_argument("--no-memory", action="store_true")
    rs.add_argument("--no-adversary", action="store_true")
    rs.add_argument("--label", default="main", help="which run's translations to score")
    rs.set_defaults(fn=cmd_rescore)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
