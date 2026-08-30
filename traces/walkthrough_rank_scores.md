# Agent trajectory — `rank_scores`

**leaderboard · brutal**

> THE BRUTAL ONE. Stable sort on a compound key, tie detection by float equality where 0.0 == -0.0, and string ordering that differs between Python codepoint order and JS UTF-16 order.

Baseline scored **100.0%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 160 | 0 | 100.0% | True |  |

## Every model call, in order

_The response cache holds calls from every arm that ran, so both the memory-enabled and ablation variants of a translation appear here. The `mem=` suffix on a tag distinguishes them._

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

*2194 in / 2482 out · 30.636s · stop `end_turn`*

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

1. Python ints are arbitrary-precision while JS numbers lose exactness above 2**53; use BigInt for any accumulation (sums, products, price*quantity totals) whose magnitude can exceed Number.MAX_SAFE_INTEGER.
2. Mixing a float parameter into an integer computation in JS silently keeps everything in double precision; convert such inputs to BigInt (e.g. BigInt(Math.trunc(x))) before combining them with exact integer arithmetic.
3. Large JS numbers stringify in exponential form (1.261e+17) whereas Python prints full digits; produce exact integer results as BigInt (or a digit string) so serialized output matches Python's.
4. JavaScript Numbers are IEEE-754 doubles, so any integer input beyond ±2^53 silently rounds (e.g. 9007199254740993 → ...992); use BigInt for arithmetic that must reproduce Python's arbitrary-precision ints, and parse such literals as BigInt rather than through Number.
5. Python's `//` and `math.ceil(a/b)` on ints are exact at any magnitude, while JS `Math.floor(a/b)` / `Math.ceil(a/b)` first computes a lossy float quotient; emulate with BigInt division plus a remainder correction for negative operands (BigInt `/` truncates toward zero, Python `//` floors).
6. Mixing BigInt and float paths changes output formatting and value class: Python keeps `int/int` as a float (e.g. 3.3333333333333335e+21) but exact ints stay exact, so decide per-operation whether the Python result is an int (use BigInt) or a float (use Number) instead of using one numeric type throughout.
7. JavaScript numbers are IEEE-754 doubles, so any Python int beyond 2^53 silently rounds when parsed or computed; translate such integer code with BigInt (and only convert back to Number when values are provably under Number.MAX_SAFE_INTEGER).
8. Even a pass-through of a large integer literal or argument loses precision in JS, so guard integer inputs at the boundary — accept them as strings/BigInt and return BigInt or string rather than Number when exact values above 2^53 must survive.
9. Comparisons, equality checks and min/max over large integers can give wrong results in JS because distinct Python ints collapse to the same double; do such comparisons
```

</details>

**It produced:**

```javascript
```js
function isNumLike(v) {
  return typeof v === "number" || typeof v === "bigint" || typeof v === "boolean";
}

function toComparableNum(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function cmpNum(a, b) {
  const x = toComparableNum(a);
  const y = toComparableNum(b);
  if (x < y) return -1;
  if (x > y) return 1;
  if (x == y) return 0; // eslint-disable-line eqeqeq
  return 0; // NaN involved; treat as incomparable/equal
}

function cmpStr(a, b) {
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

function cmpName(a, b) {
  if (typeof a === "string" && typeof b === "string") return cmpStr(a, b);
  if (isNumLike(a) && isNumLike(b)) return cmpNum(a, b);
  throw new TypeError(
    "'<' not supported between instances of '" +
      (typeof a) +
      "' and '" +
      (typeof b) +
      "'"
  );
}

function scoresEqual(a, b) {
  if (a === null || a === undefined || b === null || b === undefined) {
    return (a === null || a === undefined) && (b === null || b === undefined);
  }
  const x = toComparableNum(a);
  const y = toComparableNum(b);
  if (typeof x === "number" && Number.isNaN(x)) return false;
  if (typeof y === "number" && Number.isNaN(y)) return false;
  return x == y; // eslint-disable-line eqeqeq
}

export function rank_scores(names, scores) {
  const n = names.length;
  const m = scores.length;
  if (n !== m) {
    throw new Error("names and scores must be the same length");
  }

  for (let i = 0; i < n; i++) {
    if (!isNumLike(scores[i])) {
      throw new TypeError(
        "bad operand type for unary -: '" + typeof scores[i] + "'"
      );
    }
  }

  const order = [];
  for (let i = 0; i < n; i++) order.push(i);

  order.sort((i, j) => {
    // key is (-score, name); descending on score
    const c = cmpNum(scores[j], scores[i]);
    if (c !== 0) return c;
    const d = cmpName(names[i], names[j]);
    if (d !== 0) return d;
    return i - j;
  });

  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let havePrev = false;

  for (let pos = 1; pos <= order.length; pos++) {
    const i = order[pos - 1];
    let rank;
    if (havePrev && scoresEqual(scores[i], prevScore)) {
      rank = prevRank;
    } e
```

### 4. `translate` — tag `translate:rank_scores:mem=True`

*1761 in / 2096 out · 27.533s · stop `end_turn`*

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

1. JavaScript numbers are IEEE-754 doubles: integer arithmetic is only exact up to 2^53-1, so any Python int math whose products or sums can exceed that must be translated with BigInt (or a decimal library), not Number.
2. Multiplication and accumulation amplify magnitude fast — even inputs well below 2^53 can produce out-of-range totals, so choose BigInt based on the worst-case result size, not the size of the inputs.
3. Once values exceed 2^53, JS also formats them in exponential notation (2.7e+16) instead of full digits; emit exact integers via BigInt#toString() to match Python's textual output.
4. JavaScript numbers are IEEE-754 doubles, so any integer with magnitude above 2^53 silently rounds when parsed or computed (e.g. -9007199254740993 becomes -9007199254740992); Python ints are unbounded, so translate integer-valued parameters and returns as BigInt when values may exceed Number.MAX_SAFE_INTEGER.
5. When a Python function merely passes an integer through or clamps/compares it (bounds, endpoints, defaults), the JS version must preserve the exact value: avoid round-tripping it through Number, parseInt, or arithmetic that would truncate it to a double.
6. Test translations at the 2^53 boundary (±9007199254740991/±9007199254740993) explicitly, since precision loss there is silent and produces off-by-one results rather than errors.
7. Python raises exceptions (e.g. ValueError) where JS silently returns a value — port every raise/validation branch explicitly as a `throw` in JS instead of letting the code fall through.
8. NaN propagates silently through JS comparisons and arithmetic (every comparison with NaN is false), so a Python guard that rejects NaN inputs must be re-implemented with an explicit `Number.isNaN(x)` check that throws.
9. When translating, check whether the Python side reaches an error via a library call's internal validation (not just an explicit `raise`), and reproduce that error condition manually in JS since JS built-ins usually don't validate.
10. Python ints are arbitrary-precision while JS numbers are IEEE-754 doubles that lose exactness above 2^53, so any arithmetic on inputs or intermediates that
```

</details>

**It produced:**

```javascript
```js
const NO_PREV = Symbol("no_prev");

function codePoints(s) {
  const out = [];
  for (const ch of s) out.push(ch.codePointAt(0));
  return out;
}

function compareNames(a, b) {
  const ta = typeof a, tb = typeof b;
  const aNum = ta === "number" || ta === "boolean" || ta === "bigint";
  const bNum = tb === "number" || tb === "boolean" || tb === "bigint";
  if (ta === "string" && tb === "string") {
    const ca = codePoints(a), cb = codePoints(b);
    const n = Math.min(ca.length, cb.length);
    for (let i = 0; i < n; i++) {
      if (ca[i] < cb[i]) return -1;
      if (ca[i] > cb[i]) return 1;
    }
    if (ca.length < cb.length) return -1;
    if (ca.length > cb.length) return 1;
    return 0;
  }
  if (aNum && bNum) {
    if (a < b) return -1;
    if (b < a) return 1;
    return 0;
  }
  throw new TypeError(
    `'<' not supported between instances of '${ta}' and '${tb}'`
  );
}

function negate(x) {
  const t = typeof x;
  if (t === "bigint") return -x;
  if (t === "number") return -x;
  if (t === "boolean") return -(x ? 1 : 0);
  throw new TypeError(`bad operand type for unary -: '${t}'`);
}

function compareNeg(a, b) {
  if (a < b) return -1;
  if (b < a) return 1;
  return 0;
}

export function rank_scores(names, scores) {
  if (names == null || scores == null || names.length === undefined || scores.length === undefined) {
    throw new TypeError("object of this type has no len()");
  }
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const n = names.length;
  const negs = new Array(n);
  for (let i = 0; i < n; i++) negs[i] = negate(scores[i]);

  const order = Array.from({ length: n }, (_, i) => i);
  order.sort((i, j) => {
    const c = compareNeg(negs[i], negs[j]);
    if (c !== 0) return c;
    const d = compareNames(names[i], names[j]);
    if (d !== 0) return d;
    return 0;
  });

  const out = [];
  let prevScore = NO_PREV;
  let prevRank = 0;
  for (let pos = 1; pos <= n; pos++) {
    const i = order[pos - 1];
    const s = scores[i];
    let rank;
    if (prevScore !== NO_PREV && s == prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = s;
    }
    out.push({ name: names[i], score: s, rank: rank });
  }
  return out;
}
```
```

### 5. `translate` — tag `translate:rank_scores:mem=True`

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

### 6. `translate` — tag `translate:rank_scores:mem=True`

*2015 in / 2256 out · 25.487s · stop `end_turn`*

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

1. JavaScript numbers are IEEE-754 doubles: integer arithmetic is only exact up to 2^53-1, so any Python int math whose products or sums can exceed that must be translated with BigInt (or a decimal library), not Number.
2. Multiplication and accumulation amplify magnitude fast — even inputs well below 2^53 can produce out-of-range totals, so choose BigInt based on the worst-case result size, not the size of the inputs.
3. Once values exceed 2^53, JS also formats them in exponential notation (2.7e+16) instead of full digits; emit exact integers via BigInt#toString() to match Python's textual output.
4. JavaScript numbers are IEEE-754 doubles, so any integer with magnitude above 2^53 silently rounds when parsed or computed (e.g. -9007199254740993 becomes -9007199254740992); Python ints are unbounded, so translate integer-valued parameters and returns as BigInt when values may exceed Number.MAX_SAFE_INTEGER.
5. When a Python function merely passes an integer through or clamps/compares it (bounds, endpoints, defaults), the JS version must preserve the exact value: avoid round-tripping it through Number, parseInt, or arithmetic that would truncate it to a double.
6. Test translations at the 2^53 boundary (±9007199254740991/±9007199254740993) explicitly, since precision loss there is silent and produces off-by-one results rather than errors.
7. JavaScript functions fall off the end returning `undefined` instead of raising, so make sure every branch — including loops that finish without hitting a `return` — ends with an explicit `return` of the accumulated result, mirroring Python's final return statement.
8. When porting Python code that builds a collection (list/set/dict) and returns it, initialize the JS container before the loop and return that same variable; a `return` placed inside the loop body or a missing final return silently yields `undefined` rather than an empty/partial collection.
9. Python's `set`/`dict` deduplicate and preserve insertion order for keys; emulate with `Set`/`Map` (whose iteration order is insertion order) rather than plain objects, whose numeric-looking keys get reordered and can drop expected entries
```

</details>

**It produced:**

```javascript
```js
const NO_PREV = Symbol("no_prev");

function isNum(x) {
  return typeof x === "number" || typeof x === "bigint";
}

function cmpStrings(a, b) {
  const A = Array.from(a);
  const B = Array.from(b);
  const n = Math.min(A.length, B.length);
  for (let i = 0; i < n; i++) {
    const ca = A[i].codePointAt(0);
    const cb = B[i].codePointAt(0);
    if (ca < cb) return -1;
    if (ca > cb) return 1;
  }
  if (A.length < B.length) return -1;
  if (A.length > B.length) return 1;
  return 0;
}

function cmpValues(a, b) {
  if (typeof a === "string" && typeof b === "string") return cmpStrings(a, b);
  if (isNum(a) && isNum(b)) {
    if (typeof a === "number" && Number.isNaN(a)) return 0;
    if (typeof b === "number" && Number.isNaN(b)) return 0;
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
  }
  if (typeof a === "boolean" && isNum(b)) return cmpValues(a ? 1 : 0, b);
  if (isNum(a) && typeof b === "boolean") return cmpValues(a, b ? 1 : 0);
  if (typeof a === "boolean" && typeof b === "boolean") {
    return cmpValues(a ? 1 : 0, b ? 1 : 0);
  }
  throw new TypeError(
    "'<' not supported between instances of '" +
      typeof a +
      "' and '" +
      typeof b +
      "'"
  );
}

function negate(x) {
  if (typeof x === "bigint") return -x;
  if (typeof x === "number") return -x;
  if (typeof x === "boolean") return x ? -1 : 0;
  throw new TypeError("bad operand type for unary -");
}

function eqValues(a, b) {
  if (a === NO_PREV || b === NO_PREV) return false;
  if (isNum(a) && isNum(b)) {
    if (typeof a === "number" && Number.isNaN(a)) return false;
    if (typeof b === "number" && Number.isNaN(b)) return false;
    // eslint-disable-next-line eqeqeq
    return a == b;
  }
  if (typeof a === "boolean" || typeof b === "boolean") {
    const na = typeof a === "boolean" ? (a ? 1 : 0) : a;
    const nb = typeof b === "boolean" ? (b ? 1 : 0) : b;
    if (isNum(na) && isNum(nb)) {
      // eslint-disable-next-line eqeqeq
      return na == nb;
    }
    return false;
  }
  if (typeof a === "string" && typeof b === "string") return a === b;
  return a === b;
}

export function rank_scores(names, scores) {
  const n = names.length;
  if (n !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const order = [];
  for (let i = 0; i < n; i++) order.push(i);

  const negScores = order.map((i) => negate(scores[i]));

  order.sort((x, y) => {
    const c = cmpValues(negScores[x], negScores[y]);
    if (c !== 
```

### 7. `adversary` — tag `adversary:rank_scores`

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
