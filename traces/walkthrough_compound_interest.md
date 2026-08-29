# Agent trajectory — `compound_interest`

**finance · medium**

> integer cents compounded for years exceed 2**53; every later period then compounds a rounding error.

Baseline scored **80.0%**, the agent **94.2%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 5 | 95.8% | True |  |
| 1 | adversarial-probe | 132 | 8 | 93.9% | True | 12 proposed inputs added |
| 2 | repair-1 | 132 | 6 | 95.5% | True |  |
| 3 | repair-2 | 132 | 6 | 95.5% | False | rejected: no measured gain |
| 4 | repair-3 | 132 | 6 | 95.5% | False | rejected: no measured gain |
| 5 | stop | 132 | 6 | 95.5% | False | halted: two rounds with no measured gain |

## Every model call, in order

### 1. `baseline` — tag `baseline:compound_interest`

*255 in / 196 out · 3.888s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```
```

</details>

**It produced:**

```javascript
```javascript
export function compound_interest(principal_cents, rate_bp, periods) {
    if (periods < 0) {
        throw new Error("periods cannot be negative");
    }
    if (rate_bp < 0) {
        throw new Error("rate cannot be negative");
    }
    if (periods > 1000) {
        throw new Error("periods too large");
    }
    let amount = principal_cents;
    for (let i = 0; i < periods; i++) {
        amount = amount + Math.floor((amount * rate_bp) / 10000);
    }
    return amount;
}
```
```

### 2. `translate` — tag `translate:compound_interest:mem=False`

*493 in / 924 out · 13.627s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```
```

</details>

**It produced:**

```javascript
```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  if (periods < 0) {
    throw new Error("periods cannot be negative");
  }
  if (rate_bp < 0) {
    throw new Error("rate cannot be negative");
  }
  if (periods > 1000) {
    throw new Error("periods too large");
  }
  let amount = BigInt(principal_cents);
  const rate = BigInt(rate_bp);
  const n = Number(periods);
  for (let i = 0; i < n; i++) {
    amount = amount + floorDivBig(amount * rate, 10000n);
  }
  return amount;
}
```
```

### 3. `translate` — tag `translate:compound_interest:mem=True`

*1814 in / 757 out · 9.784s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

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
9. Python `set`/`dict` iteration order is not JavaScript's: JS Set/Map preserve insertion order while CPython sets of small ints happen to come out ascending — never rely on incidental ordering; sort explicitly (with a n
```

</details>

**It produced:**

```javascript
```js
function toBigInt(x, name) {
  if (typeof x === 'bigint') return x;
  if (typeof x === 'number') {
    if (!Number.isFinite(x) || !Number.isInteger(x)) {
      throw new TypeError(name + " must be an integer");
    }
    return BigInt(x);
  }
  if (typeof x === 'string') {
    try {
      return BigInt(x.trim());
    } catch (e) {
      throw new TypeError(name + " must be an integer");
    }
  }
  throw new TypeError(name + " must be an integer");
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  const p = toBigInt(periods, "periods");
  const r = toBigInt(rate_bp, "rate_bp");
  const principal = toBigInt(principal_cents, "principal_cents");

  if (p < 0n) {
    throw new Error("periods cannot be negative");
  }
  if (r < 0n) {
    throw new Error("rate cannot be negative");
  }
  if (p > 1000n) {
    throw new Error("periods too large");
  }

  let amount = principal;
  for (let i = 0n; i < p; i++) {
    amount = amount + floorDiv(amount * r, 10000n);
  }
  return amount;
}
```
```

### 4. `adversary` — tag `adversary:compound_interest`

*407 in / 375 out · 7.882s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

The generic fuzzer already covers these shapes:
int, int, int (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[[-1,1,1],[-1,1,50],[-12345,250,10],[-100,9999,3],[1,10000,60],[100,10000,1000],[9007199254740993,1,1],[1000000000000000000,10000,100],[100,1,1000],[100.5,250,4],[100,250.5,4],[100,250,3.7]]
```

### 5. `repair` — tag `repair:compound_interest:r1`

*1045 in / 4005 out · 49.812s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

Your current JavaScript:

```javascript
function toBigInt(x, name) {
  if (typeof x === 'bigint') return x;
  if (typeof x === 'number') {
    if (!Number.isFinite(x) || !Number.isInteger(x)) {
      throw new TypeError(name + " must be an integer");
    }
    return BigInt(x);
  }
  if (typeof x === 'string') {
    try {
      return BigInt(x.trim());
    } catch (e) {
      throw new TypeError(name + " must be an integer");
    }
  }
  throw new TypeError(name + " must be an integer");
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  const p = toBigInt(periods, "periods");
  const r = toBigInt(rate_bp, "rate_bp");
  const principal = toBigInt(principal_cents, "principal_cents");

  if (p < 0n) {
    throw new Error("periods cannot be negative");
  }
  if (r < 0n) {
    throw new Error("rate cannot be negative");
  }
  if (p > 1000n) {
    throw new Error("periods too large");
  }

  let amount = principal;
  for (let i = 0n; i < p; i++) {
    amount = amount + floorDiv(amount * r, 10000n);
  }
  return amount;
}
```

Differential testing ran 132 generated inputs. 8 diverged.

Failing cases (one per divergence class):
  input: 9007199254740993, 1, 1
    [int_precision] at <return>: python=9008099974666467 js=9008099974666466
  input: 100.5, 250, 4
    [error_vs_value] at <return>: python=108.5 js=raised TypeError

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function parseNum(x, name) {
  if (typeof x === 'bigint') return { isInt: true, b: x };
  if (typeof x === 'boolean') return { isInt: true, b: x ? 1n : 0n };
  if (typeof x === 'number') {
    if (Number.isInteger(x)) return { isInt: true, b: BigInt(x) };
    return { isInt: false, f: x };
  }
  if (typeof x === 'string') {
    const s = x.trim();
    try {
      return { isInt: true, b: BigInt(s) };
    } catch (e) {
      const n = Number(s);
      if (s !== '' && Number.isFinite(n)) {
        if (Number.isInteger(n)) return { isInt: true, b: BigInt(n) };
        return { isInt: false, f: n };
      }
      throw new TypeError(name + " must be a number");
    }
  }
  throw new TypeError(name + " must be a number");
}

function isNegative(v) {
  return v.isInt ? v.b < 0n : v.f < 0;
}

function greaterThan(v, limitBigInt) {
  return v.isInt ? v.b > limitBigInt : v.f > Number(limitBigInt);
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

function asFloat(v) {
  return v.isInt ? Number(v.b) : v.f;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  const p = parseNum(periods, "periods");
  const r = parseNum(rate_bp, "rate_bp");
  const principal = parseNum(principal_cents, "principal_cents");

  if (isNegative(p)) {
    throw new Error("periods cannot be negative");
  }
  if (isNegative(r)) {
    throw new Error("rate cannot be negative");
  }
  if (greaterThan(p, 1000n)) {
    throw new Error("periods too large");
  }

  if (!p.isInt) {
    throw new TypeError("'float' object cannot be interpreted as an integer");
  }

  const n = Number(p.b);

  if (principal.isInt && r.isInt) {
    let amount = principal.b;
    const rate = r.b;
    for (let i = 0; i < n; i++) {
      amount = amount + floorDiv(amount * rate, 10000n);
    }
    return amount;
  }

  // Float semantics (mirrors Python's float // behaviour)
  let amount = asFloat(principal);
  const rate = asFloat(r);
  for (let i = 0; i < n; i++) {
    amount = amount + Math.floor((amount * rate) / 10000);
  }
  return amount;
}
```
```

### 6. `repair` — tag `repair:compound_interest:r1`

*830 in / 2578 out · 34.461s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

Your current JavaScript:

```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  if (periods < 0) {
    throw new Error("periods cannot be negative");
  }
  if (rate_bp < 0) {
    throw new Error("rate cannot be negative");
  }
  if (periods > 1000) {
    throw new Error("periods too large");
  }
  let amount = BigInt(principal_cents);
  const rate = BigInt(rate_bp);
  const n = Number(periods);
  for (let i = 0; i < n; i++) {
    amount = amount + floorDivBig(amount * rate, 10000n);
  }
  return amount;
}
```

Differential testing ran 132 generated inputs. 9 diverged.

Failing cases (one per divergence class):
  input: 9007199254740993, 1, 1
    [int_precision] at <return>: python=9008099974666467 js=9008099974666466
  input: 100.5, 250, 4
    [error_vs_value] at <return>: python=108.5 js=raised RangeError

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

function isIntegerValue(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "string") return /^[+-]?\d+$/.test(x.trim());
  if (typeof x === "number") return Number.isInteger(x);
  return false;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  if (periods < 0) {
    throw new Error("periods cannot be negative");
  }
  if (rate_bp < 0) {
    throw new Error("rate cannot be negative");
  }
  if (periods > 1000) {
    throw new Error("periods too large");
  }

  const n = Number(periods);

  // If both principal and rate are integral, use exact BigInt arithmetic to
  // avoid floating-point precision loss. Otherwise mirror Python's float
  // floor-division semantics.
  if (isIntegerValue(principal_cents) && isIntegerValue(rate_bp)) {
    let amount = BigInt(principal_cents);
    const rate = BigInt(rate_bp);
    for (let i = 0; i < n; i++) {
      amount = amount + floorDivBig(amount * rate, 10000n);
    }
    return amount;
  } else {
    let amount = Number(principal_cents);
    const rate = Number(rate_bp);
    for (let i = 0; i < n; i++) {
      amount = amount + Math.floor((amount * rate) / 10000);
    }
    return amount;
  }
}
```
```

### 7. `repair` — tag `repair:compound_interest:r2`

*1110 in / 2741 out · 32.846s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

Your current JavaScript:

```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

function isIntegerValue(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "string") return /^[+-]?\d+$/.test(x.trim());
  if (typeof x === "number") return Number.isInteger(x);
  return false;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  if (periods < 0) {
    throw new Error("periods cannot be negative");
  }
  if (rate_bp < 0) {
    throw new Error("rate cannot be negative");
  }
  if (periods > 1000) {
    throw new Error("periods too large");
  }

  const n = Number(periods);

  // If both principal and rate are integral, use exact BigInt arithmetic to
  // avoid floating-point precision loss. Otherwise mirror Python's float
  // floor-division semantics.
  if (isIntegerValue(principal_cents) && isIntegerValue(rate_bp)) {
    let amount = BigInt(principal_cents);
    const rate = BigInt(rate_bp);
    for (let i = 0; i < n; i++) {
      amount = amount + floorDivBig(amount * rate, 10000n);
    }
    return amount;
  } else {
    let amount = Number(principal_cents);
    const rate = Number(rate_bp);
    for (let i = 0; i < n; i++) {
      amount = amount + Math.floor((amount * rate) / 10000);
    }
    return amount;
  }
}
```

Differential testing ran 132 generated inputs. 7 diverged.

Failing cases (one per divergence class):
  input: 9007199254740993, 1, 1
    [int_precision] at <return>: python=9008099974666467 js=9008099974666466
  input: 100, 250, 3.7
    [error_vs_value] at <return>: python=raised TypeError js=108

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

function makeError(name, message) {
  const e = new Error(message);
  e.name = name;
  return e;
}

function valueError(message) {
  return makeError("ValueError", message);
}

function typeError(message) {
  return makeError("TypeError", message);
}

function isIntLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isInteger(x);
  if (typeof x === "string") return /^[+-]?\d+$/.test(x.trim());
  return false;
}

function isNumericLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isFinite(x) || Number.isNaN(x) || !Number.isFinite(x);
  return false;
}

function toBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x === "boolean") return x ? 1n : 0n;
  if (typeof x === "string") return BigInt(x.trim());
  // number known to be an integer
  return BigInt(x);
}

function toNum(x) {
  if (typeof x === "bigint") return Number(x);
  if (typeof x === "boolean") return x ? 1 : 0;
  if (typeof x === "string") return Number(x.trim());
  return x;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  // Python would raise TypeError when comparing / iterating non-numeric or
  // non-integer values; mirror that here.
  if (!isNumericLike(periods) && typeof periods !== "number") {
    throw typeError("'" + typeof periods + "' object cannot be compared");
  }
  if (typeof periods === "number" && Number.isNaN(periods)) {
    // NaN comparisons are all false in both languages; range() then fails.
    throw typeError("'float' object cannot be interpreted as an integer");
  }
  if (!isNumericLike(rate_bp)) {
    throw typeError("unsupported operand type for comparison");
  }

  const periodsNum = typeof periods === "bigint" ? Number(periods) : toNum(periods);
  const rateNum = toNum(rate_bp);

  if (periodsNum < 0) {
    throw valueError("periods cannot be negative");
  }
  if (rateNum < 0) {
    throw valueError("rate cannot be negative");
  }
  if (periodsNum > 1000) {
    throw valueError("periods too large");
  }

  // range() requires an integer.
  if (!isIntLike(periods) || typeof periods === "string") {
    throw typeError("'float' object cannot be interpreted as an integer");
  }

  const n = periodsNum;

  // If both princip
```

### 8. `repair` — tag `repair:compound_interest:r2`

*1452 in / 4448 out · 50.447s · stop `end_turn`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

Your current JavaScript:

```javascript
function parseNum(x, name) {
  if (typeof x === 'bigint') return { isInt: true, b: x };
  if (typeof x === 'boolean') return { isInt: true, b: x ? 1n : 0n };
  if (typeof x === 'number') {
    if (Number.isInteger(x)) return { isInt: true, b: BigInt(x) };
    return { isInt: false, f: x };
  }
  if (typeof x === 'string') {
    const s = x.trim();
    try {
      return { isInt: true, b: BigInt(s) };
    } catch (e) {
      const n = Number(s);
      if (s !== '' && Number.isFinite(n)) {
        if (Number.isInteger(n)) return { isInt: true, b: BigInt(n) };
        return { isInt: false, f: n };
      }
      throw new TypeError(name + " must be a number");
    }
  }
  throw new TypeError(name + " must be a number");
}

function isNegative(v) {
  return v.isInt ? v.b < 0n : v.f < 0;
}

function greaterThan(v, limitBigInt) {
  return v.isInt ? v.b > limitBigInt : v.f > Number(limitBigInt);
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

function asFloat(v) {
  return v.isInt ? Number(v.b) : v.f;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  const p = parseNum(periods, "periods");
  const r = parseNum(rate_bp, "rate_bp");
  const principal = parseNum(principal_cents, "principal_cents");

  if (isNegative(p)) {
    throw new Error("periods cannot be negative");
  }
  if (isNegative(r)) {
    throw new Error("rate cannot be negative");
  }
  if (greaterThan(p, 1000n)) {
    throw new Error("periods too large");
  }

  if (!p.isInt) {
    throw new TypeError("'float' object cannot be interpreted as an integer");
  }

  const n = Number(p.b);

  if (principal.isInt && r.isInt) {
    let amount = principal.b;
    const rate = r.b;
    for (let i = 0; i < n; i++) {
      amount = amount + floorDiv(amount * rate, 10000n);
    }
    return amount;
  }

  // Float semantics (mirrors Python's float // behaviour)
  let amount = asFloat(principal);
  const rate = asFloat(r);
  for (let i = 0; i < n; i++) {
    amount = amount + Math.floor((amount * rate) / 10000);
  }
  return amount;
}
```

Differential testing ran 132 generated inputs. 6 diverged.

Failing cases (one per divergence class):
  input: 9007199254740993, 1, 1
    [int_precision] at <return>: python=9008099974666467 js=9008099974666466

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function exactFromDecimalString(s) {
  const m = /^([+-]?)(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?$/.exec(s);
  if (!m) return null;
  const intPart = m[2] || '';
  const frac = m[3] || '';
  if (intPart === '' && frac === '') return null;
  const negative = m[1] === '-';
  const exp = m[4] ? parseInt(m[4], 10) : 0;
  const digits = intPart + frac;
  // number of digits that lie before the decimal point after applying exponent
  const pointPos = intPart.length + exp;

  const applySign = (b) => (negative ? -b : b);

  if (pointPos >= digits.length) {
    const zeros = pointPos - digits.length;
    if (zeros > 100000) {
      // absurdly large; fall back to float semantics
      const f = Number(s);
      if (!Number.isFinite(f)) return null;
      return Number.isInteger(f)
        ? { isInt: true, b: applySign(BigInt(Math.abs(f))) }
        : { isInt: false, f };
    }
    const base = digits === '' ? 0n : BigInt(digits);
    return { isInt: true, b: applySign(base * 10n ** BigInt(zeros)) };
  }

  const cut = pointPos < 0 ? 0 : pointPos;
  const tail = digits.slice(cut);
  if (/^0*$/.test(tail)) {
    const head = digits.slice(0, cut);
    return { isInt: true, b: applySign(head === '' ? 0n : BigInt(head)) };
  }

  const f = Number(s);
  if (!Number.isFinite(f)) return null;
  return { isInt: false, f };
}

function parseNum(x, name) {
  if (typeof x === 'bigint') return { isInt: true, b: x };
  if (typeof x === 'boolean') return { isInt: true, b: x ? 1n : 0n };
  if (typeof x === 'number') {
    if (Number.isInteger(x)) return { isInt: true, b: BigInt(x) };
    return { isInt: false, f: x };
  }
  if (typeof x === 'string') {
    const s = x.trim();
    try {
      return { isInt: true, b: BigInt(s) };
    } catch (e) {
      const parsed = exactFromDecimalString(s);
      if (parsed) return parsed;
      const n = Number(s);
      if (s !== '' && Number.isFinite(n)) {
        if (Number.isInteger(n)) return { isInt: true, b: BigInt(n) };
        return { isInt: false, f: n };
      }
      throw new TypeError(name + " must be a number");
    }
  }
  throw new TypeError(name + " must be a number");
}

function isNegative(v) {
  return v.isInt ? v.b < 0n : v.f < 0;
}

function greaterThan(v, limitBigInt) {
  return v.isInt ? v.b > limitBigInt : v.f > Number(limitBigInt);
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

function asFloat(v) {
  return v.isInt ? Number(v.b) : v
```

### 9. `repair` — tag `repair:compound_interest:r3`

*1779 in / 8000 out · 117.182s · stop `max_tokens`*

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
def compound_interest(principal_cents, rate_bp, periods):
    """Compound at rate_bp basis points for n periods, staying in integer cents."""
    if periods < 0:
        raise ValueError("periods cannot be negative")
    if rate_bp < 0:
        raise ValueError("rate cannot be negative")
    if periods > 1000:
        raise ValueError("periods too large")
    amount = principal_cents
    for _ in range(periods):
        amount = amount + (amount * rate_bp) // 10000
    return amount

```

Your current JavaScript:

```javascript
function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

function makeError(name, message) {
  const e = new Error(message);
  e.name = name;
  return e;
}

function valueError(message) {
  return makeError("ValueError", message);
}

function typeError(message) {
  return makeError("TypeError", message);
}

function isIntLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isInteger(x);
  if (typeof x === "string") return /^[+-]?\d+$/.test(x.trim());
  return false;
}

function isNumericLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isFinite(x) || Number.isNaN(x) || !Number.isFinite(x);
  return false;
}

function toBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x === "boolean") return x ? 1n : 0n;
  if (typeof x === "string") return BigInt(x.trim());
  // number known to be an integer
  return BigInt(x);
}

function toNum(x) {
  if (typeof x === "bigint") return Number(x);
  if (typeof x === "boolean") return x ? 1 : 0;
  if (typeof x === "string") return Number(x.trim());
  return x;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  // Python would raise TypeError when comparing / iterating non-numeric or
  // non-integer values; mirror that here.
  if (!isNumericLike(periods) && typeof periods !== "number") {
    throw typeError("'" + typeof periods + "' object cannot be compared");
  }
  if (typeof periods === "number" && Number.isNaN(periods)) {
    // NaN comparisons are all false in both languages; range() then fails.
    throw typeError("'float' object cannot be interpreted as an integer");
  }
  if (!isNumericLike(rate_bp)) {
    throw typeError("unsupported operand type for comparison");
  }

  const periodsNum = typeof periods === "bigint" ? Number(periods) : toNum(periods);
  const rateNum = toNum(rate_bp);

  if (periodsNum < 0) {
    throw valueError("periods cannot be negative");
  }
  if (rateNum < 0) {
    throw valueError("rate cannot be negative");
  }
  if (periodsNum > 1000) {
    throw valueError("periods too large");
  }

  // range() requires an integer.
  if (!isIntLike(periods) || typeof periods === "string") {
    throw typeError("'float' object cannot be interpreted as an integer");
  }

```

</details>

**It produced:**

```javascript

```

### 10. `lesson` — tag `lesson:compound_interest`

*443 in / 280 out · 5.818s · stop `end_turn`*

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
  input: 9007199254740993, 3, 3
    [int_precision] at <return>: python=9015308166257252 js=9015308166257251

Failing cases (one per divergence class):
  input: 9007199254740993, 1, 1
    [int_precision] at <return>: python=9008099974666467 js=9008099974666466
  input: 100.5, 250, 4
    [error_vs_value] at <return>: python=108.5 js=raised TypeError

Divergence classes actually observed: error_vs_value, int_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["JavaScript Numbers are IEEE-754 doubles, so any integer arithmetic that can exceed 2^53 silently rounds; port Python int math to BigInt to keep exact results.",
 "BigInt cannot be mixed with Number in arithmetic or comparisons (it throws TypeError), so when converting to BigInt, first check the inputs are integral and keep a plain-Number code path for float arguments.",
 "When wrapping Python ints as BigInt, convert every operand and literal in the expression (including exponents, accumulators and returned values) and convert back with Number() only where a float result is expected."]
```
