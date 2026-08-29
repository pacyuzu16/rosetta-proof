# Rosetta Proof

**An agent that ports code between languages and then proves it didn't change
the behaviour.**

Built for the micro1 Frontier Engineering Challenge 2026.

---

## The problem

A team has a Python service they need in JavaScript. Someone asks a model to
translate it. Ninety seconds later there is a clean, idiomatic, well-named
JavaScript module that reads exactly like the original.

A reviewer skims it. The logic matches line for line. The tests — ported by the
same model, from the same happy-path examples — pass. It ships.

Here are four translations produced that way. Each one looks right:

| Call | Python | JavaScript |
|---|---|---|
| `top_n([10, 9, 1, 100, 2], 3)` | `100` | `9` |
| `wrap_index(-1, 3)` | `2` | `-1` |
| `wrap_index(3, 0)` | raises `ZeroDivisionError` | returns `NaN` |
| `round_half(2.5)` | `2` | `3` |

`Array.prototype.sort()` compares stringified elements, so the leaderboard
ranks wrong. `%` is remainder in JS and modulo in Python, so the ring buffer
indexes a full period off on every negative input. Dividing by an empty buffer
stops raising and starts returning `NaN`, which flows downstream as a number.
`round()` is half-to-even in Python and half-up in JS, so the invoice is a cent
out — every time a total lands on a half.

None of these crash. None fail a happy-path test. Every one of them is a wrong
answer delivered with total confidence.

> The syntax translates. The semantics quietly don't.

## Who has this problem

The engineer running a **language migration** — a Python service moving to
Node, a Java library being rewritten in Go, COBOL to anything. Not a greenfield
build: a port, where the old system is the specification and "the same as
before" is the entire requirement.

Their bottleneck is not writing the code. A model does that in seconds. Their
bottleneck is **establishing that the new code means the same thing as the old
code**, and their only tools are reading it carefully and hoping the test suite
was good. Reading does not catch `-0.0`. The test suite was written by someone
who never thought about astral characters.

So the port is either shipped on faith, or it crawls — line-by-line review by
the one person who remembers why the original was written that way. Both are
bad, and the second is why migrations that were scoped in weeks run for years.

**Why solving it is valuable.** The cost of these bugs is not the debugging. It
is the eighteen months where an invoice is a cent light, a ranking is subtly
wrong, and nobody knows, because nothing ever crashed. This is exactly where
"AI can produce convincing code in seconds" stops being a productivity story
and becomes a liability one.

## What this does

The agent treats a translation as a **claim to be tested**, not a deliverable
to be handed over.

```
  Python source
       |
       v
  [translator] -- carries the learned pitfall library
       |
       v
  [adversary] -- proposes inputs aimed at THIS function's logic
       |
       v
  +--> [differential probe] -- run both, hundreds of generated inputs
  |         |                  classify every difference
  |         v
  |    divergences?  -- no --> done
  |         | yes
  |         v
  +--- [repairer] -- shown real failing cases, fixes the cause
            |        (kept only if measured equivalence improves)
            v
      [librarian] -- extracts what generalises, for later tasks
```

Four agent roles, each earning its place:

- **translator** — writes the port, carrying lessons learned from earlier tasks
- **adversary** — proposes inputs a type signature can't invent (a well-formed
  CSV row, a tie in a leaderboard)
- **repairer** — is shown the actual input, the actual Python result and the
  actual JavaScript result, and fixes the cause rather than the case
- **librarian** — turns observed failures into transferable lessons

The loop is closed by **execution, not by the model's opinion of its own work.**
A repair is accepted only if measured equivalence actually improves; a
confident-but-worse rewrite is rolled back.

## The hard part

Not the translating. The **judging**.

"Are these two outputs the same?" has no obvious answer across two type
systems. A naive JSON diff reports a mountain of phantom failures on a
*correct* translation — Python tuples arrive as arrays, `int` 5 and `float` 5.0
are one number in JS, dict key order shifts. Drown the real bugs in that noise
and the tool is worthless.

So the equivalence relation is written down explicitly, in two modes:

- **pragmatic** tolerates differences the target language forces
  (tuple→array, `None`→`null`, int/float unification) and records them as notes
- **strict** counts every one of them

Keeping both is the point: `strict` measures how much of the "equivalent"
verdict rests on our own leniency. Sixteen divergence classes are distinguished
— `int_precision`, `sign_of_zero`, `dict_key_collision`, `unicode_normalization`,
`error_vs_value` and the rest — because the class is what tells the repairer
what to actually fix. "Use BigInt" and "reorder your arithmetic" are different
repairs for what a diff would call the same failure.

## Results

Twelve tasks, 1,560 generated cases per arm, `claude-opus-5` at `--effort
medium`. Both arms get the same model, the same corpus and the same evaluation
suite (seed 1234); the advanced arm repaired against a separate development
suite (seed 7) it was not scored on.

| Metric | Simple baseline | Agent solution | Change |
|---|---|---|---|
| Semantic equivalence rate | 67.3% | **94.4%** | **+27.1pp** |
| …excluding lossy-boundary cases | 74.2% | **99.9%** | **+25.8pp** |
| Silent divergence rate | 14.7% | **5.6%** | **−9.2pp** |
| Tasks fully equivalent | 3/12 | **8/12** | **+5** |
| Tasks that would not run at all | 2/12 | **0/12** | **−2** |
| Cost per task | ~$0.005 | ~$0.18 | ×36 |
| Wall time per task | 4.6s | 90.6s | ×20 |

Full data in [`results/run.json`](results/run.json); re-measurable offline with
`python -m rosetta_proof.cli rescore`.

**Read the second row carefully, because it is the honest one.** 107 of the
baseline's failures are precision destroyed at the *language boundary* — a
Python integer above 2⁵³ is already rounded by the time a JS function receives
it. No translation can recover that. Both arms suffer it equally, so it is
separated out and reported rather than folded into either arm's score.

Setting that aside, the agent's translations diverge from the Python source on
**1 case in 1,560 (0.06%)** — and that one is the same boundary effect in
disguise: `9007199254740992` and `9007199254740993` are distinct Python
integers that collapse to one JS number, so a set deduplicates them. It is left
in the count on purpose. An exclusion rule that grows until nothing fails is
not a measurement.

### Per task

| Task | Difficulty | Baseline | Agent |
|---|---|---|---|
| slugify | hard | **0.0%** (would not run) | 100.0% |
| truncate_words | hard | **0.0%** (would not run) | 100.0% |
| group_lengths | medium | 33.3% | 100.0% |
| diff_lists | hard | 48.3% | 48.3% (boundary-bound) |
| invoice_total | medium | 71.7% | 91.7% |
| paginate | easy | 77.5% | 93.3% |
| compound_interest | medium | 80.0% | 94.2% |
| normalize_ws | medium | 98.3% | 100.0% |
| histogram | hard | 99.3% | 100.0% |
| median | medium | 100.0% | 100.0% |
| rank_scores | **brutal** | 100.0% | 100.0% |
| parse_csv_row | hard | 100.0% | 100.0% |

### What the baseline actually got wrong

| Class | Cases | What it means |
|---|---|---|
| `boundary_precision` | 107 | unfixable; affects both arms |
| `missing_key` | 72 | dict entries silently lost |
| `int_precision` | 15 | genuine precision bugs inside the safe range |
| `error_vs_value` | 12 | **returned `NaN` where Python raised** |
| `sign_of_zero` | 9 | `-0.0` where Python gives `0` |
| other | 15 | length, string, float-epsilon, extra-key |

### The result I did not expect

`rank_scores` — stable sort on a compound key, tie detection by float equality,
`-0.0` versus `0.0`, and string ordering — was labelled *brutal* before any run.
The one-shot baseline scored **100%**. So did `parse_csv_row` and `median`.

A frontier model is far better at this than the premise assumed. The failures
are not where a human would predict them, which is precisely the argument for
measuring instead of reviewing.

### Ablations: which components earned their place?

**The learned pitfall library did not.** The `--no-memory` arm is *identical on
all 12 tasks* — same equivalence, same silent rate, same 8/12 fully equivalent,
same 0/12 unrunnable. The runs genuinely diverged (round counts differ; the
cache holds separate `mem=True`/`mem=False` translations for 11 tasks) and
still converged to the same place.

Memory and verification are **substitutes here, not complements**, and
verification wins because its evidence is *specific*. A generic lesson carried
from `paginate` is strictly weaker than the concrete failing case from the task
in front of you. Once the repair loop supplies the second, the first is
redundant. The capability stays in the code; the claim is withdrawn. Optimising
for cost, the librarian would be the first thing cut — 13% of calls, no
measured gain.

**The adversary did.** Its `--no-adversary` ablation was cut short when the $5
budget ran out, so its contribution is reported from the main run instead: on
the same candidate translation, **132 proposed cases exposed 24 divergences the
generic fuzzer missed** (18% hit rate; 12 of 12 on `group_lengths`). That
measures coverage, not end-to-end impact — the stronger number was not bought,
and is not claimed. See CHANGELOG Stage 12.

**What actually produced the gain** is the verification loop: execute both
implementations, classify every difference, show the repairer real failing
cases, and accept a repair only when measured equivalence improves.

## Reproducing this

See **[docs/reproduction.md](docs/reproduction.md)**. It needs Python and Node,
nothing else — no Docker, no services, no network.

```bash
python3 -m rosetta_proof.cli demo      # the core claim, ~2s, no key
python3 -m rosetta_proof.cli rescore   # the full results table, no key, $0
```

`rescore` re-executes all 1,560 cases against the committed translations and
regenerates every number in the table above. It is fully deterministic.

`eval --mode replay` replays the agent loop itself from the committed response
cache. It works for the calls whose cache entries match the current code, but
some were invalidated when the divergence classifier was corrected (CHANGELOG
Stage 10) — the cache is keyed on the exact request, so it goes stale in
storage rather than quietly serving the wrong thing. Re-recording it needs a
key and roughly $2 of tokens, which the project budget did not stretch to.

## Layout

| Path | What it is |
|---|---|
| `rosetta_proof/compare.py` | the equivalence relation and divergence taxonomy |
| `rosetta_proof/generators.py` | adversarial input generation, landmine catalogue |
| `rosetta_proof/probe.py` | the differential probe the agents call |
| `rosetta_proof/sandbox.py` | isolated execution, timeouts, memory limits |
| `rosetta_proof/prompts.py` | **every instruction that shapes an agent** |
| `rosetta_proof/agents/` | baseline arm and the advanced pipeline |
| `rosetta_proof/corpus/` | the 12 tasks and their specs |
| `CHANGELOG.md` | **the Improvement Changelog** |
| `traces/` | agent trajectories and the response cache |
| `results/` | run outputs, translations, learned pitfalls |

## What existed before the competition

Nothing. Every file here was written during the challenge window. The
dependencies are the Python standard library, Node's standard library, and the
`anthropic` SDK — there is no vendored prior work and no pre-existing project
this was built on top of.

## Main failure mode

**The verifier could not distinguish "the translation is wrong" from "the
interface is lossy", and that sent a capable agent on an unwinnable quest.**

On `diff_lists` the agent produced 130 lines faithfully emulating CPython — set
identity semantics, NaN handling, CPython's smaller-operand intersection
ordering, codepoint string comparison, exact `TypeError` message wording. It is
the best piece of code in this project.

It scored 48.3%, identical to the naive baseline, because every failure was
precision destroyed before the function was called. The agent then spent two
repair rounds rewriting correct code, and *both* attempts produced modules that
would not load. Rollback caught them; the stall-halt stopped the bleeding. The
task ended exactly where it started, having consumed the largest share of any
task's budget.

The fix — attributing precision loss to the boundary rather than the port — is
Stage 10 of the changelog. But the failure mode generalises well past this
project: **a repair loop is only as good as its oracle's ability to say *why*
something failed, not merely *that* it did.** An oracle that reports the wrong
cause does not slow an agent down. It actively drives it to damage working code,
confidently, for as many rounds as you are willing to pay for.

Secondary, and worth naming: the learned library skews toward whatever failed
most. Eleven of nineteen lessons concern 2⁵³ and BigInt, because that dominated
the observed evidence. Memory learned from failure inherits the shape of that
failure, and my near-duplicate filter was too permissive to prevent it.

## Hot take

Everyone building agents instruments *whether* the check passed. Almost nobody
instruments *why it failed* with enough precision to act on — and that gap is
where agentic loops quietly burn money.

We watched it happen. Given "these outputs differ", a very capable model
concluded its own correct code must be at fault and rewrote it twice, breaking
it both times. Given "these differ because the input was already rounded before
your function ran", the same evidence stops being a bug report and becomes a
fact about the interface — which no amount of cleverness inside the function
can fix.

The lesson we would take into the next agent: **spend your engineering on the
oracle's taxonomy, not on the agent's prompt.** Our headline gain came from
verification rather than from better instructions, and our worst waste came
from a verifier that was right about *what* and wrong about *why*. A loop that
can only say pass/fail will always eventually tell a confident model to break
something that worked.
