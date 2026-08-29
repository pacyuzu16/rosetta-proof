# Reproduction guide

Written for someone starting from a clean machine with none of this installed.

The main result reproduces with **no API key and no cost**, because every model
response used to produce it is committed to this repository. Only re-recording
a fresh run needs a key.

---

## 1. Prerequisites

| Need | Minimum | Verified on | Check |
|---|---|---|---|
| Python | 3.10 | 3.14.6 | `python3 --version` |
| Node.js | 18 | v24.16.0 | `node --version` |

Nothing else. No Docker, no database, no services, no network access for the
replay path. Both runtimes ship the standard libraries this uses.

Verified on macOS 15 (Darwin 25.6.0, arm64). The code is POSIX-portable; on
Linux the memory ceiling is enforced by `RLIMIT_AS` exactly as on macOS. On
Windows use WSL — `resource` limits are POSIX-only and the sandbox falls back
to wall-clock timeouts alone.

## 2. Setup

```bash
git clone <repository-url>
cd rosetta-proof
```

That is the whole setup for the replay path. To re-record a run you also need
the SDK:

```bash
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

## 3. What data is required

None external. The corpus — twelve Python functions with their input specs —
lives in `rosetta_proof/corpus/`. It is synthetic in the sense that the
functions were written for this project, and realistic in the sense that each
is the kind of routine a production system contains (invoice totalling,
pagination, slug generation, competition ranking, CSV parsing). No third-party
code is vendored and no personal or licensed data is used.

## 4. The commands

### 4a. The deterministic demo — no LLM, no key, ~2 seconds

Start here. It shows the core claim without any model involved:

```bash
python3 -m rosetta_proof.cli demo
```

Expect four functions, a table of divergence classes, and the smallest input
that exposes each bug — including `top_n([10, 9, 1, 100, 2], 3)` returning
`100` in Python and `9` in JavaScript.

### 4b. The main result — no key, $0

```bash
python3 -m rosetta_proof.cli rescore
```

Re-executes all 1,560 cases against the translations committed under
`results/translations/`, re-runs every comparison locally, and regenerates the
metrics table into `results/rescored.json`. Roughly **30 seconds**, fully
deterministic, no network.

This is the path that reproduces the reported numbers.

### 4b-ii. Replaying the agent loop — no key, $0, partial

```bash
python3 -m rosetta_proof.cli eval --mode replay
```

Serves model responses from `traces/cache/` instead of calling the API.

**This currently stops on a cache miss at `lesson:invoice_total`, and that is
expected.** The divergence classifier was corrected after the recorded run
(CHANGELOG Stage 10, boundary-precision attribution). That changed how a
divergence is *described*, which changed the text shown to the repair and
lesson agents, which changed their cache keys. The cache is keyed on the exact
request, so it goes stale in storage rather than silently serving a response to
a different question.

Re-recording it costs roughly $2 of tokens; the project budget was exhausted
first. The reported result does not depend on it — `rescore` reproduces every
number offline, and `traces/cache/` still contains all 80 recorded calls for
inspection.

### 4c. Re-recording live — needs a key, costs money

```bash
export ANTHROPIC_API_KEY=sk-ant-...
# Identity-linked keys additionally need:
export ANTHROPIC_WORKSPACE_ID=wrkspc_...

./.venv/bin/python -m rosetta_proof.cli eval --mode auto
```

`auto` serves from cache and calls the API only on a miss, so an interrupted
run resumes without re-billing. `--mode live` forces fresh calls.

### 4d. The ablations

```bash
python3 -m rosetta_proof.cli eval --mode replay --no-memory \
    --out results/run_nomemory.json     # learned pitfalls off
python3 -m rosetta_proof.cli eval --mode replay --no-adversary \
    --out results/run_noadversary.json  # proposed inputs off
```

### 4e. The baseline on its own

The baseline arm runs inside every `eval` invocation and is reported in the
same table — there is no separate command, by design. Both arms get the same
model, the same corpus and the same evaluation suite; running them together
makes it impossible to accidentally compare across different conditions.

## 5. What output to expect

A per-task line, then the summary table:

```
METRIC                                BASELINE       AGENT        CHANGE
--------------------------------------------------------------------------
Semantic equivalence rate                ...%        ...%        ...pp
Silent divergence rate                   ...%        ...%        ...pp
Tasks fully equivalent                  ../12       ../12          ...
```

Artifacts written:

| Path | Contents |
|---|---|
| `results/run.json` | every number in the table, per task, plus round history |
| `results/translations/{baseline,advanced}/*.mjs` | the actual translated code |
| `results/learned_pitfalls.json` | what the librarian extracted |
| `results/traces.json` | per-task agent trajectories |
| `traces/cache/*.json` | one file per model call: full request and response |

## 6. Determinism

- Input generation is seeded. The repair loop uses seed **7**; scoring uses
  seed **1234**. Same seed, same cases, every run.
- `PYTHONHASHSEED=0` is set for every candidate subprocess.
- Execution and comparison are fully deterministic — replay reproduces the
  numbers exactly.
- Live runs will not match exactly. The model is sampled, and the repair loop
  is closed by measurement, so a different translation leads down a different
  path. This is why the cache is committed: the *reported* result is
  reproducible even though the model is not.

## 7. Runtime and cost

| | Replay | Live |
|---|---|---|
| Full corpus | 1–2 min | ~25 min |
| API cost | $0 | see below |

Measured on the first live run: **$0.27 for one task** (8 calls, 4.6K input
and 9.9K output tokens) on `claude-opus-5` at `--effort medium`, with adaptive
thinking. Output tokens dominate, because thinking is billed as output.

Full corpus live is therefore roughly **$3**, and each ablation arm somewhat
less since the baseline calls are served from cache.

Pricing used for the cost column is recorded in `rosetta_proof/model.py`
(`PRICING`), cached 2026-06-24. Re-check at
<https://www.anthropic.com/pricing> if the numbers matter to you.

## 8. Troubleshooting

**`anthropic-workspace-id is required`** — an identity-linked key must name a
workspace. Find the id at console.anthropic.com → Settings → Workspaces and
export `ANTHROPIC_WORKSPACE_ID`.

**`python module failed to load`** — the probe reports this rather than scoring
a broken module as 0%. It means a candidate translation is syntactically
invalid, not that the two implementations disagree.

**Node "cannot find module"** — candidate translations are written to
`.rp_work/`. That directory is disposable; delete it and re-run.
