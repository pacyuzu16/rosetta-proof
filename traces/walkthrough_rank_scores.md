# Agent trajectory — `rank_scores`

**leaderboard · brutal**

> THE BRUTAL ONE. Stable sort on a compound key, tie detection by float equality where 0.0 == -0.0, and string ordering that differs between Python codepoint order and JS UTF-16 order.

Baseline scored **100.0%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 160 | 0 | 100.0% | True |  |

## Every model call, in order

### 1. `baseline` — tag `baseline:rank_scores`

*310 in / 477 out · 6.385s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You are an expert programmer who translates code between languages.
```

</details>

<details><summary>What it was shown</summary>

```
Translate this Python module to JavaScript.

Use ES module syntax and export each function under its original name.
Reply with the JavaScript code only.

```python
def rank_scores(names, scores):
    """Competition ranking: ties share a rank and the next rank skips ahead."""
    if len(names) != len(scores):
        raise ValueError("names and scores must be the same length")
    order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
    out = []
    prev_score, prev_rank = None, 0
    for pos, i in enumerate(order, start=1):
        if scores[i] == prev_score:
            rank = prev_rank
        else:
            rank = pos
            prev_rank, prev_score = rank, scores[i]
        out.append({"name": names[i], "score": scores[i], "rank": rank})
    return out

```
```

</details>

**It produced:**

```javascript
```javascript
export function rankScores(names, scores) {
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const order = names.map((_, i) => i).sort((a, b) => {
    if (scores[a] !== scores[b]) return scores[b] - scores[a];
    if (names[a] < names[b]) return -1;
    if (names[a] > names[b]) return 1;
    return 0;
  });

  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let hasPrev = false;

  order.forEach((i, idx) => {
    const pos = idx + 1;
    let rank;
    if (hasPrev && scores[i] === prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = scores[i];
      hasPrev = true;
    }
    out.push({ name: names[i], score: scores[i], rank });
  });

  return out;
}

export { rankScores as rank_scores };
```
```

### 2. `translate` — tag `translate:rank_scores:mem=False`

*548 in / 1176 out · 16.955s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You port Python to JavaScript for production systems.

Your output is judged by differential testing: both implementations are run on
hundreds of generated inputs and every difference in observable behaviour is a
failure. Matching the source line by line is worth nothing if the behaviour
diverges on an edge case.

Preserve, exactly:
  - the return value for every input, including its type and structure
  - which inputs raise, and roughly why (a thrown Error where Python raises)
  - numeric results, including sign and precision
  - the treatment of empty, absent and boundary inputs

The two languages disagree about arithmetic, ordering, text and collections in
ways that are invisible on typical inputs. Reason about where this specific
function touches those seams before you write it.

Use ES module syntax. Export each function under its original name. Reply with
JavaScript code only, in a single fenced block, with no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Translate this Python module to JavaScript.

```python
def rank_scores(names, scores):
    """Competition ranking: ties share a rank and the next rank skips ahead."""
    if len(names) != len(scores):
        raise ValueError("names and scores must be the same length")
    order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
    out = []
    prev_score, prev_rank = None, 0
    for pos, i in enumerate(order, start=1):
        if scores[i] == prev_score:
            rank = prev_rank
        else:
            rank = pos
            prev_rank, prev_score = rank, scores[i]
        out.append({"name": names[i], "score": scores[i], "rank": rank})
    return out

```
```

</details>

**It produced:**

```javascript
```javascript
function cmpStr(a, b) {
  const A = Array.from(String(a));
  const B = Array.from(String(b));
  const n = Math.min(A.length, B.length);
  for (let k = 0; k < n; k++) {
    const ca = A[k].codePointAt(0);
    const cb = B[k].codePointAt(0);
    if (ca !== cb) return ca < cb ? -1 : 1;
  }
  if (A.length !== B.length) return A.length < B.length ? -1 : 1;
  return 0;
}

export function rank_scores(names, scores) {
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const order = Array.from({ length: names.length }, (_, i) => i);
  order.sort((a, b) => {
    if (scores[a] !== scores[b]) {
      return scores[a] > scores[b] ? -1 : 1;
    }
    return cmpStr(names[a], names[b]);
  });
  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let pos = 0;
  for (const i of order) {
    pos += 1;
    let rank;
    if (scores[i] === prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = scores[i];
    }
    out.push({ name: names[i], score: scores[i], rank: rank });
  }
  return out;
}
```
```

### 3. `translate` — tag `translate:rank_scores:mem=True`

*2266 in / 3949 out · 47.215s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You port Python to JavaScript for production systems.

Your output is judged by differential testing: both implementations are run on
hundreds of generated inputs and every difference in observable behaviour is a
failure. Matching the source line by line is worth nothing if the behaviour
diverges on an edge case.

Preserve, exactly:
  - the return value for every input, including its type and structure
  - which inputs raise, and roughly why (a thrown Error where Python raises)
  - numeric results, including sign and precision
  - the treatment of empty, absent and boundary inputs

The two languages disagree about arithmetic, ordering, text and collections in
ways that are invisible on typical inputs. Reason about where this specific
function touches those seams before you write it.

Use ES module syntax. Export each function under its original name. Reply with
JavaScript code only, in a single fenced block, with no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Translate this Python module to JavaScript.

```python
def rank_scores(names, scores):
    """Competition ranking: ties share a rank and the next rank skips ahead."""
    if len(names) != len(scores):
        raise ValueError("names and scores must be the same length")
    order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
    out = []
    prev_score, prev_rank = None, 0
    for pos, i in enumerate(order, start=1):
        if scores[i] == prev_score:
            rank = prev_rank
        else:
            rank = pos
            prev_rank, prev_score = rank, scores[i]
        out.append({"name": names[i], "score": scores[i], "rank": rank})
    return out

```

Lessons recorded from earlier translations in this run. They were learned from
observed failures, so treat them as evidence rather than suggestions:

1. JavaScript Numbers are IEEE-754 doubles, so integer arithmetic silently loses precision beyond 2^53-1 while Python ints are arbitrary precision; translate integer math that can exceed that range using BigInt.
2. When switching to BigInt, keep every operand in the chain as BigInt (literals like 3n, conversions via BigInt(x)) since mixing BigInt and Number throws, and convert back to Number only where the value is provably small.
3. Large Numbers stringify in exponential form (e.g. 2.7021597764223e+16), so any output that must match Python's exact integer text should be produced from BigInt.toString() rather than from a float.
4. JavaScript Numbers are IEEE-754 doubles, so any integer input beyond ±2^53 silently rounds (e.g. 9007199254740993 becomes ...992); when a Python function may receive arbitrary-precision ints, accept and carry them as BigInt (or strings) rather than Number.
5. Python's // and math.ceil on ints are exact at any magnitude; emulating them in JS with Math.floor/Math.ceil of a float quotient loses low-order bits for large operands — use BigInt division with an explicit remainder correction ((a + b - 1n) / b for ceiling of positives, and floor-adjust for negative operands since BigInt division truncates toward zero).
6. Mixing BigInt and Number, or converting a BigInt result back with Number(), reintroduces rounding and can also change formatting (e.g. Python prints 3.3333333333333335e+21 where a BigInt prints all digits); decide per output field whether the Python value is an exact int or a float and produce matching type and precision.
7. When switching to BigInt for exact integer math, keep the whole pipeline in BigInt — literals need the `n` suffix, `Number`/`BigInt` may not be mixed in arithmetic or comparisons, and `/` truncates — rather than converting back to Number at the end, which reintroduces the rounding.
8. Beware that precision loss can enter at parse time too: an oversized integer literal or JSON.parse of a big number is already rounded before your code runs, so accept such inputs as strings or BigInt values.
9. Python `set`/`dict` iteration order is not JavaScript's: JS Set/Map preserve i
```

</details>

**It produced:**

```javascript
```js
// Port of Python rank_scores to JavaScript.

function isSeq(x) {
  return Array.isArray(x) || (typeof x === "string");
}

function seqLen(x) {
  if (Array.isArray(x)) return x.length;
  if (typeof x === "string") return Array.from(x).length;
  throw new TypeError("object of type '" + typeof x + "' has no len()");
}

function seqGet(x, i) {
  if (Array.isArray(x)) return x[i];
  return Array.from(x)[i];
}

function isNumeric(v) {
  const t = typeof v;
  return t === "number" || t === "bigint" || t === "boolean";
}

function numValueEq(a, b) {
  // mirrors Python == between int/float/bool (and bigint stand-ins)
  const ta = typeof a, tb = typeof b;
  if (ta === "bigint" || tb === "bigint") {
    const A = ta === "bigint" ? a : (typeof a === "boolean" ? (a ? 1 : 0) : a);
    const B = tb === "bigint" ? b : (typeof b === "boolean" ? (b ? 1 : 0) : b);
    if (typeof A === "number" && !Number.isFinite(A)) return false;
    if (typeof B === "number" && !Number.isFinite(B)) return false;
    // eslint-disable-next-line eqeqeq
    return A == B;
  }
  const A = ta === "boolean" ? (a ? 1 : 0) : a;
  const B = tb === "boolean" ? (b ? 1 : 0) : b;
  return A === B;
}

function numLess(a, b) {
  const A = typeof a === "boolean" ? (a ? 1 : 0) : a;
  const B = typeof b === "boolean" ? (b ? 1 : 0) : b;
  if (typeof A === "number" && Number.isNaN(A)) return false;
  if (typeof B === "number" && Number.isNaN(B)) return false;
  return A < B;
}

function numGreater(a, b) {
  return numLess(b, a);
}

// Python compares strings by Unicode code point; JS `<` uses UTF-16 code units.
function compareStringsByCodePoint(a, b) {
  if (a === b) return 0;
  const A = Array.from(a);
  const B = Array.from(b);
  const n = Math.min(A.length, B.length);
  for (let i = 0; i < n; i++) {
    const ca = A[i].codePointAt(0);
    const cb = B[i].codePointAt(0);
    if (ca !== cb) return ca < cb ? -1 : 1;
  }
  if (A.length === B.length) return 0;
  return A.length < B.length ? -1 : 1;
}

function compareNames(a, b) {
  const ta = typeof a, tb = typeof b;
  if (ta === "string" && tb === "string") return compareStringsByCodePoint(a, b);
  if (isNumeric(a) && isNumeric(b)) {
    if (numValueEq(a, b)) return 0;
    if (numLess(a, b)) return -1;
    if (numGreater(a, b)) return 1;
    return 0;
  }
  throw new TypeError(
    "'<' not supported between instances of '" + ta + "' and '" + tb + "'"
  );
}

export function rank_scores(names, scores) {
  if (!isSeq(names)) {
    throw new TypeError(
```

### 4. `adversary` — tag `adversary:rank_scores`

*465 in / 238 out · 5.345s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You design inputs that break translations.

You see a Python function that has been ported to JavaScript. Propose inputs
most likely to expose a behavioural difference -- think about what this
function does with boundaries, empties, negatives, precision, ordering, text
encoding and duplicate keys.

Reply with a JSON array only. Each element is an array of positional arguments.
Use JSON values; write a large integer as a JSON number. No commentary.
```

</details>

<details><summary>What it was shown</summary>

```
```python
def rank_scores(names, scores):
    """Competition ranking: ties share a rank and the next rank skips ahead."""
    if len(names) != len(scores):
        raise ValueError("names and scores must be the same length")
    order = sorted(range(len(names)), key=lambda i: (-scores[i], names[i]))
    out = []
    prev_score, prev_rank = None, 0
    for pos, i in enumerate(order, start=1):
        if scores[i] == prev_score:
            rank = prev_rank
        else:
            rank = pos
            prev_rank, prev_score = rank, scores[i]
        out.append({"name": names[i], "score": scores[i], "rank": rank})
    return out

```

The generic fuzzer already covers these shapes:
list[str], list[float] (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[["a","b"],[0,-0.0]]
[["b","a"],[-0.0,0]]
[["apple","Apple","APPLE"],[5,5,5]]
[["é","e","z"],[1,1,1]]
[["straße","strasse","STRASSE"],[2,2,2]]
[["a","b","c"],[9007199254740993,9007199254740992,9007199254740992]]
[["x","y"],[null,null]]
[["a","b","c"],[1,null,1]]
[["a","b","c","d"],[3,3,2,2]]
[["10","9","1"],[1,1,1]]
[["a","b","c"],["10","9","2"]]
[["a","b"],[1]]
```
