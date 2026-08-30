# Improvement Changelog

How this project got from "run both versions and diff the output" to something
whose numbers mean anything. Every row is a change that was actually made, the
evidence that prompted it, and what happened next. Experiments that were
removed are here too — they are the ones that taught the most.

Stages 1–8 are the measurement apparatus and contain no LLM at all. That
ordering was deliberate: a verification loop is only as trustworthy as the
verifier, and an agent tuned against a lying oracle learns to lie convincingly.

---

## Stage 1 — Baseline apparatus: run both, compare JSON

**Tried.** The obvious thing. Execute the Python and the JavaScript on the same
inputs, serialise both to JSON, compare.

**Evidence.** Immediate garbage. A *correct* translation reported divergences
on nearly every structured return value: Python tuples arrived as arrays,
`int` 5 and `float` 5.0 became one JS number, dict key order shifted.

**Decision.** Kept the architecture, threw away the comparison. "Are these the
same?" across two type systems is a judgement call, and it has to be written
down explicitly rather than delegated to `==`.

---

## Stage 2 — A wire format that loses nothing

**Tried.** A tagged encoding mirrored across `py_runner.py` and
`js_runner.mjs`: floats as exact IEEE-754 bits, integers as decimal strings
(Python's are unbounded), explicit tags for tuple / set / dict / bytes /
undefined.

**Evidence.** Round-trips exactly, including `-0.0`, NaN and integers past
2⁵³. Canonicalising NaN's payload bits stopped engine-specific noise.

**Decision.** Kept. Everything downstream depends on the transport being
lossless — a comparator cannot detect what the encoding already destroyed.

---

## Stage 3 — An explicit equivalence relation

**Tried.** Two documented modes. `pragmatic` tolerates differences the target
language forces (tuple→array, `None`→`null`/`undefined`, int/float unification)
and records them as notes. `strict` counts them as divergences.

**Evidence.** A faithful translation of a four-field function scored **0
divergences** in pragmatic mode while still logging 4 idiom notes per case, and
the deliberately-broken pair still failed. Signal preserved, noise gone.

**Decision.** Kept, with `strict` retained on purpose — it measures how much of
the "equivalent" verdict rests on our own leniency, which is exactly the
question a sceptical reader should ask.

---

## Stage 4 — REMOVED: promoting large integers to BigInt

**Tried.** The JS runner handed any integer beyond 2⁵³ to the candidate as a
`BigInt`, reasoning that this preserves the value faithfully.

**Evidence.** `scale(9007199254740993)` came back not as a wrong number but as
a thrown `TypeError: Cannot mix BigInt and other types`. Every large-integer
case turned into a *loud* failure.

**Decision. Removed.** This is the single most instructive mistake in the
project. Loud failures are the easy ones — something crashes, someone looks.
The bug this project exists to find is the *silent* one, and idiomatic JS
receives a `Number`. The harness was converting the interesting failure class
into a boring one. Default is now `int_policy="number"`; BigInt remains
available for translations that are deliberately BigInt-aware. Immediately
after the change the same case produced Python `9007226276338757222979` vs JS
`9.007226276338756e+21` — classified `int_precision`, which is the truth.

---

## Stage 5 — Classifying *why* numbers differ

**Tried.** First cut detected precision loss by exact round-trip: is the JS
double exactly the nearest double to Python's integer?

**Evidence.** Fragile. When error compounds through arithmetic the round-trip
no longer matches exactly, and genuine precision loss was being misfiled as
`float_epsilon` — which points a repair agent at the wrong fix entirely
(reorder your arithmetic vs. use BigInt).

**Decision.** Revised to reason about magnitude: beyond 2⁵³ a double cannot
represent consecutive integers, so a near-miss there *is* precision loss. The
exact round-trip check was kept as a fast path. Classes stay separate because
they imply different repairs.

---

## Stage 6 — Targeted generation instead of fuzzing

**Tried.** A landmine catalogue per type — 2⁵³ boundaries, `-0.0`, negative
integers, astral characters, combining marks, `"10"` vs `10` — placed one at a
time so a failing case names its own culprit.

**Evidence.** Found every planted bug at minimal witnesses:
`top_n([10, 9, 1, 100, 2], 3)` → Python `100`, JS `9`. `wrap_index(-1, 3)` →
`2` vs `-1`. `round_half(2.5)` → `2` vs `3`.

**Decision.** Kept. Random fuzzing spends its budget re-testing the same code
path; the disagreements live at boundaries and that is where the budget goes.

---

## Stage 7 — Buying back a wasted evaluation budget

**Tried.** Ran the corpus sanity check and read the per-task counts instead of
just the pass/fail.

**Evidence.** `rank_scores` used **124 of 160** cases raising length-mismatch
`ValueError` — on both sides, which the comparator scores as *equal*. The task
looked healthy and was measuring nothing. `histogram` separately hung for 31
seconds when handed `n_buckets = 2**53`.

**Decision.** Added `Spec.correlate`, declaring which list parameters must
share a length, and a realistic bound to `histogram`. Usable cases:
`rank_scores` **36 → 160**, `invoice_total` **29 → 80**. Full corpus now runs
1,560 cases in ~1.1s. The lesson generalises: a green test suite that never
reaches the function body is worse than a red one, because it is quiet.

---

## Stage 8 — Measuring the failure that actually hurts

**Tried.** Split divergences by whether JavaScript *threw* or *returned*.

**Evidence.** In the demo corpus, divergences where JS returned a confident
wrong value substantially outnumbered the ones where it crashed.

**Decision.** `silent_rate` became the headline metric. A translation that
throws gets investigated; one that returns `-0.0` where Python returns `-1`
becomes a number in a report that someone acts on.

---

## Stage 9 — The agent pipeline

**Tried.** Four roles around the probe: a translator told its output would be
executed, an adversary proposing targeted inputs, a repairer shown real failing
cases, a librarian extracting transferable lessons. Repairs accepted only on
measured improvement.

**Evidence.** Over 12 tasks and 1,560 cases per arm:

| | Baseline | Agent |
|---|---|---|
| Semantic equivalence | 67.3% | 94.4% |
| …excluding lossy boundary | 74.2% | 99.9% |
| Silent divergence rate | 14.7% | 5.6% |
| Tasks fully equivalent | 3/12 | 8/12 |
| Tasks that would not run | 2/12 | 0/12 |

**Decision.** Kept. The two largest single wins were `slugify` and
`truncate_words`, both **0% → 100%** — and both baseline failures were the same
thing: excellent logic wrapped around a speculative `import "core-js/..."` that
made the module unloadable. A strong model's failure mode is not bad reasoning;
it is shipping something that does not run.

---

## Stage 9b — REMOVED then REINSTATED: unbounded repair rounds

**Tried.** Up to four repair rounds per task, always used.

**Evidence.** On `median`, rounds 2, 3 and 4 were all rejected for no measured
gain — the model kept attacking a `ValueError`-vs-`Error` mismatch that was our
comparator's fault, not the code's. Roughly $0.10 per stuck task, and on
`diff_lists` two of the rejected attempts produced modules that would not load.

**Decision.** Added a halt after two consecutive rounds with no measured gain.
Rollback-on-no-improvement was already in place and is what stopped the broken
attempts from being adopted. Both are load-bearing: without rollback the agent
would have shipped regressions with total confidence.

---

## Stage 10 — Attributing the failure, not just detecting it

**Tried.** Read `diff_lists`, the one task the agent could not move (48.3% →
48.3%, five rounds).

**Evidence.** All 61 failures were `int_precision` on inputs already beyond
2⁵³ — values destroyed crossing the language boundary *before the function ran*.
The agent had written 130 lines faithfully emulating CPython set semantics,
NaN identity, intersection ordering and exact `TypeError` wording. The code was
right. The verifier was blaming it for damage it could not have caused.

**Decision.** Divergences whose *inputs* already exceeded 2⁵³ are classified
`boundary_precision` and reported as their own row, never folded into either
arm's score. Re-scoring the same translations moved the agent from 94.4% to
**99.9%** on translation fidelity, and the baseline from 67.3% to 74.2% — the
gap narrowed, which is the point. A correction that only ever flatters you is
not a correction.

One residual was deliberately left in the count: `9007199254740992` and
`...93` are distinct Python integers that collapse to one JS number, so a set
deduplicates them and a length differs. An exclusion rule that grows until
nothing fails is not a measurement.

---

## Stage 11 — REMOVED from the claim: the learned pitfall library

**Tried.** After each task the librarian turned observed divergences into
transferable lessons, carried into later translations. 19 lessons accumulated
across 7 tasks, including genuinely sharp ones — *"JS object keys are coerced
to strings, so distinct Python dict keys like 1 and '1' collapse into one
entry"*.

**Evidence.** The `--no-memory` ablation is **identical on all 12 tasks**.
Same equivalence, same silent rate, same 8/12 fully equivalent, same 0/12
unrunnable. The runs took genuinely different paths — round counts differ, and
the cache holds separate `mem=True`/`mem=False` translations for 11 tasks — and
still converged to the same place.

**Decision. The capability stays in the code; the claim comes out of the
report.** Memory and verification are substitutes here rather than complements,
and verification wins because its evidence is *specific*: a generic lesson from
`paginate` is strictly weaker than the concrete failing case from the task in
front of you. Once the repair loop supplies the second, the first is redundant.

Secondary observation: 11 of the 19 lessons concern 2⁵³ and BigInt, because
that dominated the observed evidence. Memory learned from failure inherits the
shape of that failure, and the near-duplicate filter was too permissive to stop
it. If this were re-run for cost rather than completeness, the librarian would
be the first thing cut — it is roughly 13% of calls for no measured gain.

---

## Stage 12 — REMOVED from the claim: the adversarial input proposer

**Tried.** An agent that reads the function and proposes inputs aimed at its
specific logic, widening the suite the repair loop works against.

**Evidence, first attempt.** The `--no-adversary` ablation showed **+9.0pp**
and one fewer unrunnable module. A large, clean win.

**It was an artifact.** `slugify` in that arm scored 0% with "Unexpected end of
input". The model had hit its 8,000-token ceiling emitting a large Unicode
table, and the truncated file was written to disk and scored as a failed
translation. The pipeline never checked `stop_reason`. See Stage 15.

**Evidence, after the fix.** Identical to the full pipeline on all 12 tasks.
94.4%, 8/12 fully equivalent, 0/12 unrunnable, zero per-task difference.

**Decision.** The capability stays; the claim is withdrawn. The adversary does
add real coverage — 132 proposed cases exposed 24 divergences the generic
fuzzer missed, 12 of 12 on `group_lengths` — but those inputs are excluded from
the held-out evaluation suite by design, and the repairs they prompted did not
change the score on cases the agent had not already seen.

The near-miss is the point. A +9.0pp win, in the direction we wanted, from a
component we were proud of, produced entirely by a bug in our own harness. It
survived one review and was caught only because the number looked too good for
a single task.

---

## Stage 13 — The harness corrupted its own evidence

**Tried.** Nothing. This was found, not attempted.

**Evidence.** After the ablations, a routine re-score returned **7/12 fully
equivalent and 1/12 unrunnable**, where the reported run had 8/12 and 0/12.
`slugify` had become "javascript module failed to load: Unexpected end of
input".

All three runs wrote translations to the same `results/translations/`
directory, so each ablation overwrote the main run's artifacts. The run killed
by the credit error was interrupted mid-write and left a **truncated file**.
Re-scoring then faithfully reported that truncation as a failed translation.

**Decision.** Each run now writes to its own directory, and every artifact is
written to a temporary path and atomically renamed, so an interrupted run
cannot leave a half-written file. The affected files were restored from git and
re-scoring reproduces the reported table exactly.

The lesson is the same one as Stage 10, arriving from the opposite direction:
an evaluation harness is not a neutral observer of the experiment. Stage 10 was
a verifier that misattributed a failure. This was a verifier that *created*
one. Both produced a confident, specific, wrong number — and neither looked
like a bug from the outside.

**Provenance note, stated because it matters.** The committed translations were
written by these overlapping runs, so `results/translations/` is not
attributable to one arm alone. All three arms produced identical per-task
equivalence — which is itself the Stage 11 finding — so no reported number
depends on which one wrote a given file, and `rescore` lets anyone verify that
the committed artifacts produce the committed table.

---

## Stage 14 — Ablating the repair loop, and losing the argument

**Tried.** `--max-rounds 0`: the advanced translator and the probe, with no
repair rounds at all. Nearly free to run, since the translate calls were
already cached.

**Evidence.**

| Arm | Equivalence | Excl. boundary | Fully equivalent | Would not run |
|---|---|---|---|---|
| Simple baseline | 67.3% | 74.2% | 3/12 | 2/12 |
| Translator context only | **94.1%** | 99.7% | 8/12 | 0/12 |
| Full pipeline | 94.4% | 99.9% | 8/12 | 0/12 |

**Decision.** Reported, prominently, at the top of the ablation section.

The prompt is responsible for **+26.8pp**; the entire verification apparatus
for **+0.3pp**, paying on exactly one task (`invoice_total`, 87.5% → 91.7%).
Telling the translator that its output would be executed and that every
behavioural difference counted as failure eliminated both unrunnable modules
and closed most of the gap before a single repair round ran.

This is not the result the project set out to produce. It is the result the
project produced. Three of four components measurably did nothing, and the
fourth did almost nothing — which is precisely what the measurement was built
to be able to tell us. See the hot take.

---

## Stage 15 — Final review: four defects in the measurement

A full read-through of the code, after the results were in.

**`stop_reason` was never checked.** A response cut off at `max_tokens` was
written to disk and scored as a failed translation. This produced the false
+9.0pp in Stage 12. Fixed: truncation is detected, retried once at double the
budget, and a cached truncation is re-recorded rather than served back.

**Dict-key coercion was wrong for everything but integers.** `_cmp_dict`
mirrors how JavaScript stringifies object keys, but `None` became `"ll"` (a bad
slice of `"null"`), `True` became `"True"` instead of `"true"`, and `1.5`
became `"3/2"`. Each would invent a `missing_key` divergence on a perfectly
correct translation. Fixed against a real model of `ToPropertyKey`, with
`tests/test_dict_keys.py` covering eight coercions plus a genuine collision.

**Ablations were still overwriting shared artifacts.** Stage 13 fixed the
translations directory but missed `learned_pitfalls.json` and `traces.json`.
The README quotes 19 learned lessons; the file had drifted to 15. Every run now
writes to its own paths.

**The repair loop will not attempt an unrunnable module.** When round 0
produces a module that does not load, `infra_error` is set and the loop exits —
so the most fixable failure class is the one it refuses to touch. Documented as
a known limitation rather than fixed: correcting it means re-running the
headline experiment on a sampled model, and re-rolling a verified result 32
hours from the deadline is a worse trade than stating the gap plainly.

None of the four changed the headline numbers, which were re-verified after
each. Three of them would have put a false claim in this document.

---

## Main failure mode

See [README.md](README.md#main-failure-mode) — the verifier could not tell
"the translation is wrong" from "the interface is lossy", and drove a capable
agent to rewrite correct code twice.

## Hot take

See [README.md](README.md#hot-take) — instrument *why* a check failed, not just
*whether*. Spend the engineering on the oracle's taxonomy, not the agent's
prompt.
