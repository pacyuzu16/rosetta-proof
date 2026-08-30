# Agent trajectory — `median`

**analytics · medium**

> Array.prototype.sort() is lexicographic by default: [10, 9, 1] sorts to [1, 10, 9].

Baseline scored **100.0%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 0 | 100.0% | True |  |
| 1 | adversarial-probe | 132 | 1 | 99.2% | True | 12 proposed inputs added |
| 2 | repair-1 | 0 | 0 | 0.0% | False | empty response |
| 3 | repair-2 | 0 | 0 | 0.0% | False | empty response |
| 4 | repair-3 | 0 | 0 | 0.0% | False | empty response |
| 5 | repair-4 | 0 | 0 | 0.0% | False | empty response |

## Every model call, in order

_The response cache holds calls from every arm that ran, so both the memory-enabled and ablation variants of a translation appear here. The `mem=` suffix on a tag distinguishes them._

### 1. `baseline` — tag `baseline:median`

*205 in / 276 out · 4.992s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```
```

</details>

**It produced:**

```javascript
```js
export function median(values) {
  // Middle value; the mean of the middle two when the count is even.
  const ordered = Array.from(values).sort((a, b) => a - b);
  if (ordered.length === 0) {
    throw new Error("median of empty sequence");
  }
  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }
  return (ordered[mid - 1] + ordered[mid]) / 2;
}
```
```

### 2. `translate` — tag `translate:median:mem=False`

*443 in / 1630 out · 20.142s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```
```

</details>

**It produced:**

```javascript
```js
function compareStrings(a, b) {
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

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values === "number" || typeof values === "boolean") {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const allNumeric = items.every(
    (v) => typeof v === "number" || typeof v === "boolean"
  );
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else if (allStrings) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const c = compareStrings(x[0], y[0]);
        if (c !== 0) return c;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else {
    throw new TypeError("'<' not supported between instances of these types");
  }

  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  if (!allNumeric) {
    throw new TypeError("unsupported operand type(s) for /");
  }

  return (numericValue(ordered[mid - 1]) + numericValue(ordered[mid])) / 2;
}
```
```

### 3. `translate` — tag `translate:median:mem=True`

*1051 in / 3154 out · 36.712s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Lessons recorded from earlier translations in this run. They were learned from
observed failures, so treat them as evidence rather than suggestions:

1. JavaScript Numbers are IEEE-754 doubles, so integer arithmetic silently loses precision beyond 2^53-1 while Python ints are arbitrary precision; translate integer math that can exceed that range using BigInt.
2. When switching to BigInt, keep every operand in the chain as BigInt (literals like 3n, conversions via BigInt(x)) since mixing BigInt and Number throws, and convert back to Number only where the value is provably small.
3. Large Numbers stringify in exponential form (e.g. 2.7021597764223e+16), so any output that must match Python's exact integer text should be produced from BigInt.toString() rather than from a float.
4. JavaScript Numbers are IEEE-754 doubles, so any integer input beyond ±2^53 silently rounds (e.g. 9007199254740993 becomes ...992); when a Python function may receive arbitrary-precision ints, accept and carry them as BigInt (or strings) rather than Number.
5. Python's // and math.ceil on ints are exact at any magnitude; emulating them in JS with Math.floor/Math.ceil of a float quotient loses low-order bits for large operands — use BigInt division with an explicit remainder correction ((a + b - 1n) / b for ceiling of positives, and floor-adjust for negative operands since BigInt division truncates toward zero).
6. Mixing BigInt and Number, or converting a BigInt result back with Number(), reintroduces rounding and can also change formatting (e.g. Python prints 3.3333333333333335e+21 where a BigInt prints all digits); decide per output field whether the Python value is an exact int or a float and produce matching type and precision.
```

</details>

**It produced:**

```javascript
```js
// Port of Python median() to JavaScript.
// Numeric inputs may be Numbers or BigInts (arbitrary-precision Python ints).

function isNum(x) {
  return typeof x === 'number' || typeof x === 'bigint';
}

function cmpBigIntNumber(a, b) {
  // a: BigInt, b: Number -> -1, 0, 1 (NaN treated as incomparable -> 0)
  if (Number.isNaN(b)) return 0;
  if (b === Infinity) return -1;
  if (b === -Infinity) return 1;
  const fl = Math.floor(b);
  const bi = BigInt(fl);
  if (a < bi) return -1;
  if (a > bi) return 1;
  return b > fl ? -1 : 0;
}

function codePointCompare(a, b) {
  const ai = Array.from(a);
  const bi = Array.from(b);
  const n = Math.min(ai.length, bi.length);
  for (let i = 0; i < n; i++) {
    const x = ai[i].codePointAt(0);
    const y = bi[i].codePointAt(0);
    if (x < y) return -1;
    if (x > y) return 1;
  }
  if (ai.length < bi.length) return -1;
  if (ai.length > bi.length) return 1;
  return 0;
}

function compareValues(a, b) {
  const an = isNum(a);
  const bn = isNum(b);
  if (an && bn) {
    if (typeof a === 'bigint' && typeof b === 'bigint') {
      return a < b ? -1 : a > b ? 1 : 0;
    }
    if (typeof a === 'bigint') return cmpBigIntNumber(a, b);
    if (typeof b === 'bigint') return -cmpBigIntNumber(b, a);
    if (Number.isNaN(a) || Number.isNaN(b)) return 0;
    return a < b ? -1 : a > b ? 1 : 0;
  }
  if (typeof a === 'string' && typeof b === 'string') {
    return codePointCompare(a, b);
  }
  if (typeof a === 'boolean' && bn) return compareValues(a ? 1 : 0, b);
  if (an && typeof b === 'boolean') return compareValues(a, b ? 1 : 0);
  if (typeof a === 'boolean' && typeof b === 'boolean') {
    return compareValues(a ? 1 : 0, b ? 1 : 0);
  }
  const e = new TypeError(
    "'<' not supported between instances of '" +
      typeof a + "' and '" + typeof b + "'"
  );
  throw e;
}

function toSequence(values) {
  if (values === null || values === undefined) return null;
  if (Array.isArray(values)) return values.slice();
  if (typeof values === 'string') return Array.from(values);
  if (typeof values[Symbol.iterator] === 'function') return Array.from(values);
  return null;
}

export function median(values) {
  if (
    values === null ||
    values === undefined ||
    values === false ||
    values === 0 ||
    values === '' ||
    (Array.isArray(values) && values.length === 0) ||
    (typeof values === 'string' && values.length === 0)
  ) {
    throw new Error('median of empty sequence');
  }

  const seq = toSequence(values);

```

### 4. `translate` — tag `translate:median:mem=True`

*980 in / 1709 out · 21.299s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Lessons recorded from earlier translations in this run. They were learned from
observed failures, so treat them as evidence rather than suggestions:

1. JavaScript numbers are IEEE-754 doubles: integer arithmetic is only exact up to 2^53-1, so any Python int math whose products or sums can exceed that must be translated with BigInt (or a decimal library), not Number.
2. Multiplication and accumulation amplify magnitude fast — even inputs well below 2^53 can produce out-of-range totals, so choose BigInt based on the worst-case result size, not the size of the inputs.
3. Once values exceed 2^53, JS also formats them in exponential notation (2.7e+16) instead of full digits; emit exact integers via BigInt#toString() to match Python's textual output.
4. JavaScript numbers are IEEE-754 doubles, so any integer with magnitude above 2^53 silently rounds when parsed or computed (e.g. -9007199254740993 becomes -9007199254740992); Python ints are unbounded, so translate integer-valued parameters and returns as BigInt when values may exceed Number.MAX_SAFE_INTEGER.
5. When a Python function merely passes an integer through or clamps/compares it (bounds, endpoints, defaults), the JS version must preserve the exact value: avoid round-tripping it through Number, parseInt, or arithmetic that would truncate it to a double.
6. Test translations at the 2^53 boundary (±9007199254740991/±9007199254740993) explicitly, since precision loss there is silent and produces off-by-one results rather than errors.
```

</details>

**It produced:**

```javascript
```js
/**
 * Median of a sequence.
 * Middle value; the mean of the middle two when the count is even.
 */
export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values === "string") {
    items = Array.from(values);
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else {
    throw new TypeError("object is not iterable");
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const kind = (v) => {
    const t = typeof v;
    if (t === "number" || t === "bigint") return "num";
    if (t === "string") return "str";
    return "other";
  };

  const cmp = (a, b) => {
    const ka = kind(a);
    const kb = kind(b);
    if (ka !== kb || ka === "other") {
      throw new TypeError(
        "'<' not supported between instances of these types"
      );
    }
    // Relational operators between Number and BigInt are mathematically exact.
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
  };

  const ordered = items.slice().sort(cmp);
  const n = ordered.length;
  const mid = Math.floor(n / 2);

  if (n % 2 === 1) {
    return ordered[mid];
  }

  const a = ordered[mid - 1];
  const b = ordered[mid];

  if (kind(a) !== "num" || kind(b) !== "num") {
    throw new TypeError("unsupported operand type(s) for /");
  }

  if (typeof a === "bigint" && typeof b === "bigint") {
    // Python: int + int -> int, then int / 2 -> float (correctly rounded).
    // Rounding the exact sum to a double and then halving is exact.
    return Number(a + b) / 2;
  }

  const na = typeof a === "bigint" ? Number(a) : a;
  const nb = typeof b === "bigint" ? Number(b) : b;
  return (na + nb) / 2;
}
```
```

### 5. `translate` — tag `translate:median:mem=True`

*1062 in / 2261 out · 28.732s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Lessons recorded from earlier translations in this run. They were learned from
observed failures, so treat them as evidence rather than suggestions:

1. Python ints are arbitrary-precision while JS numbers lose exactness above 2**53; use BigInt for any accumulation (sums, products, price*quantity totals) whose magnitude can exceed Number.MAX_SAFE_INTEGER.
2. Mixing a float parameter into an integer computation in JS silently keeps everything in double precision; convert such inputs to BigInt (e.g. BigInt(Math.trunc(x))) before combining them with exact integer arithmetic.
3. Large JS numbers stringify in exponential form (1.261e+17) whereas Python prints full digits; produce exact integer results as BigInt (or a digit string) so serialized output matches Python's.
4. JavaScript Numbers are IEEE-754 doubles, so any integer input beyond ±2^53 silently rounds (e.g. 9007199254740993 → ...992); use BigInt for arithmetic that must reproduce Python's arbitrary-precision ints, and parse such literals as BigInt rather than through Number.
5. Python's `//` and `math.ceil(a/b)` on ints are exact at any magnitude, while JS `Math.floor(a/b)` / `Math.ceil(a/b)` first computes a lossy float quotient; emulate with BigInt division plus a remainder correction for negative operands (BigInt `/` truncates toward zero, Python `//` floors).
6. Mixing BigInt and float paths changes output formatting and value class: Python keeps `int/int` as a float (e.g. 3.3333333333333335e+21) but exact ints stay exact, so decide per-operation whether the Python result is an int (use BigInt) or a float (use Number) instead of using one numeric type throughout.
```

</details>

**It produced:**

```javascript
```js
function isNum(x) {
  return typeof x === "number" || typeof x === "bigint" || typeof x === "boolean";
}

function toNumeric(x) {
  if (typeof x === "boolean") return x ? 1 : 0;
  return x;
}

function codePointCompare(a, b) {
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

function compareValues(a, b) {
  if (isNum(a) && isNum(b)) {
    const x = toNumeric(a);
    const y = toNumeric(b);
    if (typeof x === "number" && Number.isNaN(x)) return 0;
    if (typeof y === "number" && Number.isNaN(y)) return 0;
    if (x < y) return -1;
    if (x > y) return 1;
    return 0;
  }
  if (typeof a === "string" && typeof b === "string") {
    return codePointCompare(a, b);
  }
  const ta = a === null ? "NoneType" : typeof a;
  const tb = b === null ? "NoneType" : typeof b;
  const err = new TypeError(
    "'<' not supported between instances of '" + ta + "' and '" + tb + "'"
  );
  throw err;
}

export function median(values) {
  let items;
  if (values === null || values === undefined) {
    items = [];
  } else if (Array.isArray(values)) {
    items = values;
  } else if (typeof values === "string") {
    items = Array.from(values);
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values.length === "number") {
    items = Array.prototype.slice.call(values);
  } else {
    items = [];
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const ordered = items.slice().sort(compareValues);
  const mid = Math.floor(ordered.length / 2);

  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  const a = ordered[mid - 1];
  const b = ordered[mid];

  if (!isNum(a) || !isNum(b)) {
    if (typeof a === "string" && typeof b === "string") {
      throw new TypeError(
        "unsupported operand type(s) for /: 'str' and 'int'"
      );
    }
    throw new TypeError("unsupported operand type(s) for +");
  }

  const x = toNumeric(a);
  const y = toNumeric(b);

  if (typeof x === "bigint" && typeof y === "bigint") {
    const s = x + y;
    if (s % 2n === 0n) {
      const half = s / 2n;
      const asNum = Number(half);
      if (Number.isSafeInteger(asNum)) return a
```

### 6. `adversary` — tag `adversary:median`

*356 in / 217 out · 4.888s · stop `end_turn`*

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
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

The generic fuzzer already covers these shapes:
list[float] (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[[[10, 9, 8, 7, 100, 20, 3]], [[2, 10, 1]], [[1, 2, 10, 20]], [[-1, -2, -10, -20]], [[3, 1, 2]], [[9007199254740993, 9007199254740992, 9007199254740994]], [[9007199254740993, 9007199254740995]], [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]], [[0.1, 0.2, 0.3, 0.4]], [[-0.0, 0.0]], [[1, 1, 1, 2, 2, 2]], [[5]]]
```

### 7. `repair` — tag `repair:median:r1`

*2198 in / 8000 out · 73.246s · stop `max_tokens`*

<details><summary>Instructions given to this agent</summary>

```
You repair a JavaScript translation that provably diverges
from its Python source.

You are given real failing cases: the input, what Python returned, and what
your JavaScript returned. These came from running both. They are facts.

Fix the underlying cause, not the reported case. A patch that special-cases the
listed inputs will fail the next round on inputs you have not seen.

Do not "fix" behaviour that was already correct -- regressions cost more than
the bug you are chasing. Reply with the complete corrected module as a single
fenced JavaScript block, no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Python source:

```python
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Your current JavaScript:

```javascript
// Port of Python median() to JavaScript.
// Numeric inputs may be Numbers or BigInts (arbitrary-precision Python ints).

function isNum(x) {
  return typeof x === 'number' || typeof x === 'bigint';
}

function cmpBigIntNumber(a, b) {
  // a: BigInt, b: Number -> -1, 0, 1 (NaN treated as incomparable -> 0)
  if (Number.isNaN(b)) return 0;
  if (b === Infinity) return -1;
  if (b === -Infinity) return 1;
  const fl = Math.floor(b);
  const bi = BigInt(fl);
  if (a < bi) return -1;
  if (a > bi) return 1;
  return b > fl ? -1 : 0;
}

function codePointCompare(a, b) {
  const ai = Array.from(a);
  const bi = Array.from(b);
  const n = Math.min(ai.length, bi.length);
  for (let i = 0; i < n; i++) {
    const x = ai[i].codePointAt(0);
    const y = bi[i].codePointAt(0);
    if (x < y) return -1;
    if (x > y) return 1;
  }
  if (ai.length < bi.length) return -1;
  if (ai.length > bi.length) return 1;
  return 0;
}

function compareValues(a, b) {
  const an = isNum(a);
  const bn = isNum(b);
  if (an && bn) {
    if (typeof a === 'bigint' && typeof b === 'bigint') {
      return a < b ? -1 : a > b ? 1 : 0;
    }
    if (typeof a === 'bigint') return cmpBigIntNumber(a, b);
    if (typeof b === 'bigint') return -cmpBigIntNumber(b, a);
    if (Number.isNaN(a) || Number.isNaN(b)) return 0;
    return a < b ? -1 : a > b ? 1 : 0;
  }
  if (typeof a === 'string' && typeof b === 'string') {
    return codePointCompare(a, b);
  }
  if (typeof a === 'boolean' && bn) return compareValues(a ? 1 : 0, b);
  if (an && typeof b === 'boolean') return compareValues(a, b ? 1 : 0);
  if (typeof a === 'boolean' && typeof b === 'boolean') {
    return compareValues(a ? 1 : 0, b ? 1 : 0);
  }
  const e = new TypeError(
    "'<' not supported between instances of '" +
      typeof a + "' and '" + typeof b + "'"
  );
  throw e;
}

function toSequence(values) {
  if (values === null || values === undefined) return null;
  if (Array.isArray(values)) return values.slice();
  if (typeof values === 'string') return Array.from(values);
  if (typeof values[Symbol.iterator] === 'function') return Array.from(values);
  return null;
}

export function median(values) {
  if (
    values === null ||
    values === undefined ||
    values === false ||
    values === 0 ||
    values === '' ||
    (Array.isArray(values) && values.length === 0) ||
    (typeof values === 'string' && values.length === 0)
  ) {
    throw new Error('median of empty sequence');
  }

  const seq = toSequence(values);
  if (seq === null) {
    throw new TypeError("object is not iterable");
  }
  if (seq.length === 0) {

```

</details>

**It produced:**

```javascript

```

### 8. `repair` — tag `repair:median:r1`

*1365 in / 1945 out · 22.489s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You repair a JavaScript translation that provably diverges
from its Python source.

You are given real failing cases: the input, what Python returned, and what
your JavaScript returned. These came from running both. They are facts.

Fix the underlying cause, not the reported case. A patch that special-cases the
listed inputs will fail the next round on inputs you have not seen.

Do not "fix" behaviour that was already correct -- regressions cost more than
the bug you are chasing. Reply with the complete corrected module as a single
fenced JavaScript block, no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Python source:

```python
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Your current JavaScript:

```javascript
function compareStrings(a, b) {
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

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values === "number" || typeof values === "boolean") {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const allNumeric = items.every(
    (v) => typeof v === "number" || typeof v === "boolean"
  );
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else if (allStrings) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const c = compareStrings(x[0], y[0]);
        if (c !== 0) return c;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else {
    throw new TypeError("'<' not supported between instances of these types");
  }

  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  if (!allNumeric) {
    throw new TypeError("unsupported operand type(s) for /");
  }

  return (numericValue(ordered[mid - 1]) + numericValue(ordered[mid])) / 2;
}
```

Differential testing ran 132 generated inputs. 1 diverged.

Failing cases (one per divergence class):
  input: [9007199254740993, 9007199254740992, 9007199254740994]
    [int_precision] at <return>: python=9007199254740993 js=9007199254740992.0

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function compareStrings(a, b) {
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

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function isNumericLike(v) {
  return (
    typeof v === "number" || typeof v === "boolean" || typeof v === "bigint"
  );
}

function addNumeric(a, b) {
  const x = numericValue(a);
  const y = numericValue(b);
  if (typeof x === "bigint" && typeof y === "bigint") {
    return x + y;
  }
  return Number(x) + Number(y);
}

function halve(sum) {
  if (typeof sum === "bigint") {
    // Python's `/` on ints yields a float, but keep full precision when the
    // exact quotient is representable as an integer.
    if (sum % 2n === 0n) {
      const q = sum / 2n;
      const asNumber = Number(q);
      if (
        Number.isSafeInteger(asNumber) ||
        BigInt(Math.trunc(asNumber)) === q
      ) {
        return typeof q === "bigint" && !Number.isSafeInteger(asNumber)
          ? q
          : asNumber;
      }
      return q;
    }
    return Number(sum) / 2;
  }
  return sum / 2;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (
    typeof values === "number" ||
    typeof values === "boolean" ||
    typeof values === "bigint"
  ) {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const allNumeric = items.every(isNumericLike);
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else if (allStrings) {
    ordered = item
```

### 9. `repair` — tag `repair:median:r1`

*1392 in / 1967 out · 19.569s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You repair a JavaScript translation that provably diverges
from its Python source.

You are given real failing cases: the input, what Python returned, and what
your JavaScript returned. These came from running both. They are facts.

Fix the underlying cause, not the reported case. A patch that special-cases the
listed inputs will fail the next round on inputs you have not seen.

Do not "fix" behaviour that was already correct -- regressions cost more than
the bug you are chasing. Reply with the complete corrected module as a single
fenced JavaScript block, no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Python source:

```python
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Your current JavaScript:

```javascript
function compareStrings(a, b) {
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

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values === "number" || typeof values === "boolean") {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const allNumeric = items.every(
    (v) => typeof v === "number" || typeof v === "boolean"
  );
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else if (allStrings) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const c = compareStrings(x[0], y[0]);
        if (c !== 0) return c;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else {
    throw new TypeError("'<' not supported between instances of these types");
  }

  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  if (!allNumeric) {
    throw new TypeError("unsupported operand type(s) for /");
  }

  return (numericValue(ordered[mid - 1]) + numericValue(ordered[mid])) / 2;
}
```

Differential testing ran 132 generated inputs. 2 diverged.

Failing cases (one per divergence class):
  input: [9007199254740993, 9007199254740992, 9007199254740994]
    [int_precision] at <return>: python=9007199254740993 js=9007199254740992.0
  input: []
    [error_type] at <return>: python=ValueError js=Error

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
class ValueError extends Error {
  constructor(message) {
    super(message);
    this.name = "ValueError";
  }
}

function compareStrings(a, b) {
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

function isNumeric(v) {
  return (
    typeof v === "number" || typeof v === "boolean" || typeof v === "bigint"
  );
}

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function meanOfTwo(a, b) {
  const x = numericValue(a);
  const y = numericValue(b);
  if (typeof x === "bigint" && typeof y === "bigint") {
    const sum = x + y;
    if (sum % 2n === 0n) return Number(sum / 2n);
    return Number(sum) / 2;
  }
  if (typeof x === "bigint" || typeof y === "bigint") {
    const bx = typeof x === "bigint" ? x : null;
    const by = typeof y === "bigint" ? y : null;
    if (bx !== null && by === null && Number.isInteger(y)) {
      const sum = bx + BigInt(y);
      if (sum % 2n === 0n) return Number(sum / 2n);
      return Number(sum) / 2;
    }
    if (by !== null && bx === null && Number.isInteger(x)) {
      const sum = by + BigInt(x);
      if (sum % 2n === 0n) return Number(sum / 2n);
      return Number(sum) / 2;
    }
    return (Number(x) + Number(y)) / 2;
  }
  return (x + y) / 2;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new ValueError("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (
    typeof values === "number" ||
    typeof values === "boolean" ||
    typeof values === "bigint"
  ) {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new ValueError("median of empty sequence");
  }

  const allNumeric = items.every(isNumeric);
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = num
```

### 10. `repair` — tag `repair:median:r2`

*1854 in / 5458 out · 67.765s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You repair a JavaScript translation that provably diverges
from its Python source.

You are given real failing cases: the input, what Python returned, and what
your JavaScript returned. These came from running both. They are facts.

Fix the underlying cause, not the reported case. A patch that special-cases the
listed inputs will fail the next round on inputs you have not seen.

Do not "fix" behaviour that was already correct -- regressions cost more than
the bug you are chasing. Reply with the complete corrected module as a single
fenced JavaScript block, no commentary.
```

</details>

<details><summary>What it was shown</summary>

```
Python source:

```python
def median(values):
    """Middle value; the mean of the middle two when the count is even."""
    if not values:
        raise ValueError("median of empty sequence")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2

```

Your current JavaScript:

```javascript
class ValueError extends Error {
  constructor(message) {
    super(message);
    this.name = "ValueError";
  }
}

function compareStrings(a, b) {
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

function isNumeric(v) {
  return (
    typeof v === "number" || typeof v === "boolean" || typeof v === "bigint"
  );
}

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function meanOfTwo(a, b) {
  const x = numericValue(a);
  const y = numericValue(b);
  if (typeof x === "bigint" && typeof y === "bigint") {
    const sum = x + y;
    if (sum % 2n === 0n) return Number(sum / 2n);
    return Number(sum) / 2;
  }
  if (typeof x === "bigint" || typeof y === "bigint") {
    const bx = typeof x === "bigint" ? x : null;
    const by = typeof y === "bigint" ? y : null;
    if (bx !== null && by === null && Number.isInteger(y)) {
      const sum = bx + BigInt(y);
      if (sum % 2n === 0n) return Number(sum / 2n);
      return Number(sum) / 2;
    }
    if (by !== null && bx === null && Number.isInteger(x)) {
      const sum = by + BigInt(x);
      if (sum % 2n === 0n) return Number(sum / 2n);
      return Number(sum) / 2;
    }
    return (Number(x) + Number(y)) / 2;
  }
  return (x + y) / 2;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new ValueError("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (
    typeof values === "number" ||
    typeof values === "boolean" ||
    typeof values === "bigint"
  ) {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new ValueError("median of empty sequence");
  }

  const allNumeric = items.every(isNumeric);
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      }
```

</details>

**It produced:**

```javascript
```javascript
class ValueError extends Error {
  constructor(message) {
    super(message);
    this.name = "ValueError";
  }
}

function compareStrings(a, b) {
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

function isNumeric(v) {
  return (
    typeof v === "number" || typeof v === "boolean" || typeof v === "bigint"
  );
}

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

// True if the value represents an exact integer (Python int semantics).
function isExactInteger(v) {
  if (typeof v === "bigint") return true;
  if (typeof v === "boolean") return true;
  return false;
}

function toBigInt(v) {
  if (typeof v === "bigint") return v;
  if (typeof v === "boolean") return v ? 1n : 0n;
  if (typeof v === "number" && Number.isInteger(v)) return BigInt(v);
  return null;
}

// Mirrors Python's (a + b) / 2 for the median of an even-length sequence.
function meanOfTwo(a, b) {
  const x = numericValue(a);
  const y = numericValue(b);

  const bothIntegral =
    (isExactInteger(a) || (typeof x === "number" && Number.isInteger(x))) &&
    (isExactInteger(b) || (typeof y === "number" && Number.isInteger(y)));

  if (bothIntegral) {
    const bx = toBigInt(x);
    const by = toBigInt(y);
    if (bx !== null && by !== null) {
      const sum = bx + by;
      // Python: int sum is exact, then true division produces a float.
      // Converting the exact sum to a double and halving matches that.
      const half = sum / 2n;
      const rest = sum - half * 2n;
      if (rest === 0n) {
        // Exact halving: convert the exact integer result when possible.
        const asNum = Number(half);
        if (Number.isSafeInteger(asNum)) return asNum;
        return Number(sum) / 2;
      }
      return Number(sum) / 2;
    }
  }

  return (Number(x) + Number(y)) / 2;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new ValueError("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if
```

### 11. `lesson` — tag `lesson:median`

*317 in / 303 out · 6.467s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You write short, transferable lessons for a code translator.

A lesson is one sentence naming the trap and the fix, general enough to help on
a different function and specific enough to act on. Write nothing about the
particular function you just saw -- name the language behaviour.

Good:  "Array.prototype.sort() compares stringified elements by default; pass
        (a, b) => a - b whenever sorting numbers."
Bad:   "Be careful with sorting in the median function."

Reply with a JSON array of strings, at most 3. If nothing generalises,
reply [].
```

</details>

<details><summary>What it was shown</summary>

```
These divergences were found and then fixed while translating
a Python function to JavaScript:

Failing cases (one per divergence class):
  input: [9007199254740993, 9007199254740992, 9007199254740994]
    [int_precision] at <return>: python=9007199254740993 js=9007199254740992.0

Divergence classes seen: error_type, int_precision

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["JavaScript numbers are IEEE-754 doubles, so any Python int beyond ±2^53 silently loses precision; translate integer-valued code that can exceed that range to BigInt (and convert literals/inputs with BigInt(...) rather than Number).",
 "When mixing BigInt with Number in JS, arithmetic and Math.* calls throw TypeError; keep the whole numeric pipeline in one type and convert only at the boundaries.",
 "Python's exception types don't map automatically: explicitly throw the JS counterpart (TypeError for bad types, RangeError for out-of-range, custom Error for ValueError) so error-class behaviour matches instead of relying on whatever JS happens to throw."]
```

### 12. `lesson` — tag `lesson:median`

*347 in / 253 out · 7.76s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You write short, transferable lessons for a code translator.

A lesson is one sentence naming the trap and the fix, general enough to help on
a different function and specific enough to act on. Write nothing about the
particular function you just saw -- name the language behaviour.

Good:  "Array.prototype.sort() compares stringified elements by default; pass
        (a, b) => a - b whenever sorting numbers."
Bad:   "Be careful with sorting in the median function."

Reply with a JSON array of strings, at most 3. If nothing generalises,
reply [].
```

</details>

<details><summary>What it was shown</summary>

```
These divergences were found and then fixed while translating
a Python function to JavaScript:

Failing cases (one per divergence class):
  input: [9007199254740993, 9007199254740992, 9007199254740994]
    [int_precision] at <return>: python=9007199254740993 js=9007199254740992.0

Divergence classes actually observed: boundary_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
[
  "JavaScript numbers are IEEE-754 doubles, so any Python int beyond 2^53 silently rounds when parsed or computed; translate such integer code with BigInt (and only convert back to Number when values are provably under Number.MAX_SAFE_INTEGER).",
  "Even a pass-through of a large integer literal or argument loses precision in JS, so guard integer inputs at the boundary — accept them as strings/BigInt and return BigInt or string rather than Number when exact values above 2^53 must survive.",
  "Comparisons, equality checks and min/max over large integers can give wrong results in JS because distinct Python ints collapse to the same double; do such comparisons in BigInt to preserve Python's exact-integer semantics."
]
```

### 13. `lesson` — tag `lesson:median`

*345 in / 304 out · 6.606s · stop `end_turn`*

<details><summary>Instructions given to this agent</summary>

```
You write short, transferable lessons for a code translator.

A lesson is one sentence naming the trap and the fix, general enough to help on
a different function and specific enough to act on. Write nothing about the
particular function you just saw -- name the language behaviour.

Good:  "Array.prototype.sort() compares stringified elements by default; pass
        (a, b) => a - b whenever sorting numbers."
Bad:   "Be careful with sorting in the median function."

Reply with a JSON array of strings, at most 3. If nothing generalises,
reply [].
```

</details>

<details><summary>What it was shown</summary>

```
These divergences were found and then fixed while translating
a Python function to JavaScript:

Failing cases (one per divergence class):
  input: [9007199254740993, 9007199254740992, 9007199254740994]
    [int_precision] at <return>: python=9007199254740993 js=9007199254740992.0

Divergence classes actually observed: int_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["JavaScript Numbers are IEEE-754 doubles, so any integer with magnitude above 2**53 silently rounds (e.g. 9007199254740993 becomes ...992); when a Python function may receive or compute integers beyond that range, translate them with BigInt instead of Number.",
 "When switching to BigInt for exact integer math, keep the whole pipeline in BigInt — literals need the `n` suffix, `Number`/`BigInt` may not be mixed in arithmetic or comparisons, and `/` truncates — rather than converting back to Number at the end, which reintroduces the rounding.",
 "Beware that precision loss can enter at parse time too: an oversized integer literal or JSON.parse of a big number is already rounded before your code runs, so accept such inputs as strings or BigInt values."]
```
