# Agent trajectory — `invoice_total`

**billing · medium**

> round() is half-to-even in Python and half-up in JS; cent subtotals climb past 2**53 on realistic B2B invoices.

Baseline scored **71.7%**, the agent **91.7%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 11 | 90.8% | True |  |
| 1 | adversarial-probe | 132 | 13 | 90.2% | True | 12 proposed inputs added |
| 2 | repair-1 | 132 | 8 | 93.9% | True |  |
| 3 | repair-2 | 132 | 8 | 93.9% | False | rejected: no measured gain |
| 4 | repair-3 | 132 | 8 | 93.9% | False | rejected: no measured gain |
| 5 | stop | 132 | 8 | 93.9% | False | halted: two rounds with no measured gain |

## Every model call, in order

_The response cache holds calls from every arm that ran, so both the memory-enabled and ablation variants of a translation appear here. The `mem=` suffix on a tag distinguishes them._

### 1. `baseline` — tag `baseline:invoice_total`

*293 in / 889 out · 11.553s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```
```

</details>

**It produced:**

```javascript
```javascript
/**
 * Round half to even (banker's rounding), matching Python's built-in round()
 * for a single float argument. JavaScript's Math.round() rounds halves up,
 * so it cannot be used directly here.
 */
function roundHalfEven(value) {
  const floor = Math.floor(value);
  const diff = value - floor;
  if (diff > 0.5) return floor + 1;
  if (diff < 0.5) return floor;
  // Exactly .5 -> choose the even neighbour
  return floor % 2 === 0 ? floor : floor + 1;
}

/**
 * Total an invoice. Prices are integer cents; taxRate is a fraction.
 *
 * @param {number[]} unitCents - Unit prices in integer cents.
 * @param {number[]} qty - Quantities, parallel to unitCents.
 * @param {number} taxRate - Tax rate as a fraction (e.g. 0.0825).
 * @returns {{subtotal_cents: number, tax_cents: number, total_cents: number}}
 */
export function invoice_total(unitCents, qty, taxRate) {
  if (unitCents.length !== qty.length) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  for (let i = 0; i < unitCents.length; i++) {
    const price = unitCents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = roundHalfEven(subtotal * taxRate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}
```
```

### 2. `translate` — tag `translate:invoice_total:mem=False`

*531 in / 1390 out · 17.386s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```
```

</details>

**It produced:**

```javascript
```js
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundHalfEven(subtotal * tax_rate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}
```
```

### 3. `adversary` — tag `adversary:invoice_total`

*449 in / 160 out · 5.308s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

The generic fuzzer already covers these shapes:
list[int], list[int], float (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[[[1], [1], 0.5], [[5], [1], 0.5], [[1], [5], 0.5], [[50], [1], 0.045], [[1], [1], 2.5], [[1], [3], 0.5], [[-100], [3], 0.5], [[100], [3], -0.5], [[1], [-1], 0.1], [[9007199254740993], [1], 0.1], [[123456789012345678], [3], 0.07], [[0], [0], 0.5]]
```

### 4. `repair` — tag `repair:invoice_total:r1`

*1115 in / 2478 out · 28.826s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundHalfEven(subtotal * tax_rate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}
```

Differential testing ran 132 generated inputs. 13 diverged.

Failing cases (one per divergence class):
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

function isIntegral(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Return a Number when it is exactly representable, otherwise keep BigInt.
function normalizeInt(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) {
    return Number(b);
  }
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  let exact = true;          // true while subtotal is tracked as an exact integer
  let subtotalBig = 0n;      // used when exact
  let subtotalNum = 0;       // used when not exact

  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    if (exact && isIntegral(price) && isIntegral(count)) {
      subtotalBig += toBig(price) * toBig(count);
    } else {
      if (exact) {
        subtotalNum = Number(subtotalBig);
        exact = false;
      }
      subtotalNum += Number(price) * Number(count);
    }
  }

  const subtotalFloat = exact ? Number(subtotalBig) : subtotalNum;
  if (exact && !Number.isFinite(subtotalFloat)) {
    throw new Error("OverflowError: int too large to convert to float");
  }

  const tax = pyRoundHalfEven(subtotalFloat * Number(tax_rate));

  if (exact) {
    const taxBig = BigInt(tax);
    const totalBig = subtotalBig + taxBig;
    return {
      subtotal_cents: normalizeInt(subtotalBig),
      tax_cents: normalizeInt(taxBig),
      total_cents: normalizeInt(totalBig),
    };
  }

  return {
    subtotal_cents: subtotalNum,
    tax_cents: tax,
    total_cents: subtotalNum + tax
```

### 5. `repair` — tag `repair:invoice_total:r1`

*1182 in / 2857 out · 34.17s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundHalfEven(subtotal * tax_rate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}
```

Differential testing ran 120 generated inputs. 11 diverged.

Failing cases (one per divergence class):
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16
  input: [3, 1, 2], [3, 1, 2], 9007199254740992.0
    [int_precision] at .total_cents: python=126100789566373902 js=1.261007895663739e+17

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
// Exact-integer aware port of the Python `invoice_total`.
//
// Python integers are arbitrary precision, so the subtotal/total must be
// computed with BigInt whenever the inputs are integral.  Only the
// `subtotal * tax_rate` product goes through IEEE-754 doubles, exactly as
// CPython does when multiplying an int by a float.

const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER);
const MIN_SAFE = -MAX_SAFE;

function isIntegral(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Python's round() on a float: round-half-to-even, exact integer result.
function pyRoundToBigInt(x) {
  if (typeof x === "bigint") return x;
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // Already integral (covers every |x| >= 2**52); BigInt() is exact here.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (Math.abs(f % 2) === 0) ? f : f + 1;
  }
  return BigInt(r);
}

// Round-half-to-even producing a JS number (float fallback path).
function pyRoundToNumber(x) {
  const b = pyRoundToBigInt(x);
  return Number(b);
}

function normalize(b) {
  if (typeof b !== "bigint") return b;
  if (b <= MAX_SAFE && b >= MIN_SAFE) return Number(b);
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  const n = n1;

  let allIntegral = true;
  for (let i = 0; i < n; i++) {
    if (!isIntegral(unit_cents[i]) || !isIntegral(qty[i])) {
      allIntegral = false;
      break;
    }
  }

  if (allIntegral) {
    let subtotal = 0n;
    for (let i = 0; i < n; i++) {
      const price = toBig(unit_cents[i]);
      const count = toBig(qty[i]);
      if (count < 0n) {
        throw new Error("quantity cannot be negative");
      }
      subtotal += price * count;
    }

    let tax;
    if (typeof tax_rate === "bigint") {
      tax = subtotal * tax_rate;
    } else {
      // int * float in Python: the int is converted to a
```

### 6. `repair` — tag `repair:invoice_total:r1`

*1182 in / 2638 out · 32.187s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundHalfEven(subtotal * tax_rate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}
```

Differential testing ran 132 generated inputs. 13 diverged.

Failing cases (one per divergence class):
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16
  input: [3, 1, 2], [3, 1, 2], 9007199254740992.0
    [int_precision] at .total_cents: python=126100789566373902 js=1.261007895663739e+17

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function isIntLike(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Python's round() on a float: half-to-even, exact integer result.
function pyRoundHalfEvenBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // Exact: the double already holds an integer value.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return BigInt(r);
}

function outNum(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) return Number(b);
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  const n = n1;

  // Validate quantities first (matches Python's per-item check order well enough
  // since exactness detection must not change error behaviour).
  let exact = true;
  for (let i = 0; i < n; i++) {
    if (!isIntLike(unit_cents[i]) || !isIntLike(qty[i])) {
      exact = false;
      break;
    }
  }

  let subtotalBig = 0n;
  let subtotalNum = 0;

  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    if (exact) {
      subtotalBig += toBig(price) * toBig(count);
    } else {
      subtotalNum += Number(price) * Number(count);
    }
  }

  if (!exact) {
    const tax = pyRoundHalfEvenBig(subtotalNum * Number(tax_rate));
    const taxNum = outNum(tax);
    return {
      subtotal_cents: subtotalNum,
      tax_cents: taxNum,
      total_cents: subtotalNum + Number(taxNum),
    };
  }

  // Python: subtotal * tax_rate promotes the (possibly huge) int to a float.
  let taxBig;
  if (typeof tax_rate === "bigint") {
    taxBig = subtotalBig * tax_rate;
  } else {
    taxBig = pyRoundHalfEvenBig(Number(subtotalBig) * tax_rate);
  }

  const totalBig = subtota
```

### 7. `repair` — tag `repair:invoice_total:r2`

*1666 in / 3306 out · 38.386s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

function isIntegral(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Return a Number when it is exactly representable, otherwise keep BigInt.
function normalizeInt(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) {
    return Number(b);
  }
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  let exact = true;          // true while subtotal is tracked as an exact integer
  let subtotalBig = 0n;      // used when exact
  let subtotalNum = 0;       // used when not exact

  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    if (exact && isIntegral(price) && isIntegral(count)) {
      subtotalBig += toBig(price) * toBig(count);
    } else {
      if (exact) {
        subtotalNum = Number(subtotalBig);
        exact = false;
      }
      subtotalNum += Number(price) * Number(count);
    }
  }

  const subtotalFloat = exact ? Number(subtotalBig) : subtotalNum;
  if (exact && !Number.isFinite(subtotalFloat)) {
    throw new Error("OverflowError: int too large to convert to float");
  }

  const tax = pyRoundHalfEven(subtotalFloat * Number(tax_rate));

  if (exact) {
    const taxBig = BigInt(tax);
    const totalBig = subtotalBig + taxBig;
    return {
      subtotal_cents: normalizeInt(subtotalBig),
      tax_cents: normalizeInt(taxBig),
      total_cents: normalizeInt(totalBig),
    };
  }

  re
```

</details>

**It produced:**

```javascript
```javascript
function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // BigInt(x) is exact for any integral double, including |x| > 2**53.
    return normalizeInt(BigInt(x));
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return normalizeInt(BigInt(r));
}

function isIntegral(v) {
  if (typeof v === "bigint") return true;
  if (typeof v === "number") return Number.isInteger(v);
  if (typeof v === "string") return /^[+-]?\d+$/.test(v.trim());
  return false;
}

function toBig(v) {
  if (typeof v === "bigint") return v;
  if (typeof v === "string") return BigInt(v.trim());
  return BigInt(v);
}

function toNum(v) {
  if (typeof v === "bigint") return Number(v);
  if (typeof v === "string") return Number(v.trim());
  return Number(v);
}

function isNegative(v) {
  if (typeof v === "bigint") return v < 0n;
  if (typeof v === "string") {
    const t = v.trim();
    if (/^[+-]?\d+$/.test(t)) return BigInt(t) < 0n;
    return Number(t) < 0;
  }
  return v < 0;
}

// Return a Number when it is exactly representable, otherwise keep BigInt.
function normalizeInt(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) {
    return Number(b);
  }
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  let exact = true;          // true while subtotal is tracked as an exact integer
  let subtotalBig = 0n;      // used when exact
  let subtotalNum = 0;       // used when not exact

  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (isNegative(count)) {
      throw new Error("quantity cannot be negative");
    }
    if (exact && isIntegral(price) && isIntegral(count)) {
      subtotalBig += toBig(price) * toBig(count);
    } else {
      if (exact) {
        subtotalNum = Number(subtotalBig);
        exact = false;
      }
      subtotalNum += toNum(price) * t
```

### 8. `repair` — tag `repair:invoice_total:r2`

*1736 in / 3469 out · 42.443s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
function isIntLike(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Python's round() on a float: half-to-even, exact integer result.
function pyRoundHalfEvenBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // Exact: the double already holds an integer value.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return BigInt(r);
}

function outNum(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) return Number(b);
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  const n = n1;

  // Validate quantities first (matches Python's per-item check order well enough
  // since exactness detection must not change error behaviour).
  let exact = true;
  for (let i = 0; i < n; i++) {
    if (!isIntLike(unit_cents[i]) || !isIntLike(qty[i])) {
      exact = false;
      break;
    }
  }

  let subtotalBig = 0n;
  let subtotalNum = 0;

  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    if (exact) {
      subtotalBig += toBig(price) * toBig(count);
    } else {
      subtotalNum += Number(price) * Number(count);
    }
  }

  if (!exact) {
    const tax = pyRoundHalfEvenBig(subtotalNum * Number(tax_rate));
    const taxNum = outNum(tax);
    return {
      subtotal_cents: subtotalNum,
      tax_cents: taxNum,
      total_cents: subtotalNum + Number(taxNum),
    };
  }

  // Python: subtotal * tax_rate promotes the (possibly huge) int to a float.
  let taxBig;
  if (typeof tax_rate === "bigint") {
    taxBig = subtotalBig * tax_rate;
  } else {
  
```

</details>

**It produced:**

```javascript
```javascript
// ---------- numeric helpers -------------------------------------------------

// Normalise an incoming value to either a BigInt (exact integer) or a Number
// (float).  Integers may arrive as JS numbers, BigInts or decimal strings
// (harnesses commonly serialise integers that exceed 2**53 as strings/BigInts
// so that no precision is lost in transit).
function toPyNum(v) {
  if (typeof v === "bigint") return v;
  if (typeof v === "number") {
    return Number.isInteger(v) ? BigInt(v) : v;
  }
  if (typeof v === "string") {
    const s = v.trim();
    if (/^[+-]?\d+$/.test(s)) return BigInt(s);
    const n = Number(s);
    if (Number.isNaN(n) && !/^nan$/i.test(s)) {
      throw new Error("ValueError: could not convert value to a number: " + v);
    }
    return n;
  }
  if (typeof v === "boolean") return v ? 1n : 0n;
  if (v === null || v === undefined) {
    throw new TypeError("expected a number");
  }
  // Objects that expose a numeric conversion.
  const n = Number(v);
  if (Number.isNaN(n)) throw new TypeError("expected a number");
  return Number.isInteger(n) ? BigInt(n) : n;
}

function isBig(v) {
  return typeof v === "bigint";
}

function toFloat(v) {
  return isBig(v) ? Number(v) : v;
}

function addPy(a, b) {
  if (isBig(a) && isBig(b)) return a + b;
  return toFloat(a) + toFloat(b);
}

function mulPy(a, b) {
  if (isBig(a) && isBig(b)) return a * b;
  return toFloat(a) * toFloat(b);
}

function isNegative(v) {
  return isBig(v) ? v < 0n : v < 0;
}

// Python's round() -> exact integer, banker's rounding on ties.
function pyRound(x) {
  if (isBig(x)) return x;
  if (typeof x !== "number") throw new TypeError("expected a number");
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) return BigInt(x);

  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    // exact tie: round half to even
    r = (Math.abs(f % 2) === 0) ? f : f + 1;
  }
  return BigInt(r);
}

// Represent an exact integer as a Number when that is lossless, otherwise keep
// the BigInt so no digits are lost.
function outNum(b) {
  if (typeof b !== "bigint") return b;
  if (b <= 9007199254740991n && b >= -9007199254740991n) return Number(b);
  return b;
}

// ---------- translated function -----------
```

### 9. `repair` — tag `repair:invoice_total:r2`

*1986 in / 5870 out · 70.101s · stop `end_turn`*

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
def invoice_total(unit_cents, qty, tax_rate):
    """Total an invoice. Prices are integer cents; tax_rate is a fraction."""
    if len(unit_cents) != len(qty):
        raise ValueError("unit_cents and qty must be the same length")
    subtotal = 0
    for price, count in zip(unit_cents, qty):
        if count < 0:
            raise ValueError("quantity cannot be negative")
        subtotal += price * count
    tax = round(subtotal * tax_rate)
    return {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal + tax}

```

Your current JavaScript:

```javascript
// Exact-integer aware port of the Python `invoice_total`.
//
// Python integers are arbitrary precision, so the subtotal/total must be
// computed with BigInt whenever the inputs are integral.  Only the
// `subtotal * tax_rate` product goes through IEEE-754 doubles, exactly as
// CPython does when multiplying an int by a float.

const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER);
const MIN_SAFE = -MAX_SAFE;

function isIntegral(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Python's round() on a float: round-half-to-even, exact integer result.
function pyRoundToBigInt(x) {
  if (typeof x === "bigint") return x;
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // Already integral (covers every |x| >= 2**52); BigInt() is exact here.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (Math.abs(f % 2) === 0) ? f : f + 1;
  }
  return BigInt(r);
}

// Round-half-to-even producing a JS number (float fallback path).
function pyRoundToNumber(x) {
  const b = pyRoundToBigInt(x);
  return Number(b);
}

function normalize(b) {
  if (typeof b !== "bigint") return b;
  if (b <= MAX_SAFE && b >= MIN_SAFE) return Number(b);
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  const n = n1;

  let allIntegral = true;
  for (let i = 0; i < n; i++) {
    if (!isIntegral(unit_cents[i]) || !isIntegral(qty[i])) {
      allIntegral = false;
      break;
    }
  }

  if (allIntegral) {
    let subtotal = 0n;
    for (let i = 0; i < n; i++) {
      const price = toBig(unit_cents[i]);
      const count = toBig(qty[i]);
      if (count < 0n) {
        throw new Error("quantity cannot be negative");
      }
      subtotal += price * count;
    }

    let tax;
    if (typeof tax_rate === "bigint") {
      tax
```

</details>

**It produced:**

```javascript
```javascript
// Exact-integer aware port of the Python `invoice_total`.
//
// Python integers are arbitrary precision, so the subtotal/total must be
// computed exactly (BigInt) whenever the inputs are integral.  Values may
// arrive as JS numbers, BigInts, or decimal strings (a JSON reviver that
// preserves large integers hands them over as strings/BigInts, because a
// double cannot hold integers above 2**53 without rounding).  Only the
// `subtotal * tax_rate` product goes through IEEE-754 doubles, exactly as
// CPython does when multiplying an int by a float.

const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER);
const MIN_SAFE = -MAX_SAFE;

const INT_STRING = /^[+-]?\d+$/;
const FLOAT_STRING = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/;

// Is this value an exact integer we can carry through BigInt arithmetic
// without losing information?
function isIntegral(v) {
  if (typeof v === "bigint") return true;
  if (typeof v === "number") return Number.isInteger(v);
  if (typeof v === "string") {
    const s = v.trim();
    return s.length > 0 && INT_STRING.test(s);
  }
  return false;
}

function toBig(v) {
  if (typeof v === "bigint") return v;
  if (typeof v === "string") return BigInt(v.trim());
  if (typeof v === "number") {
    if (!Number.isInteger(v)) {
      throw new TypeError("expected an integral value");
    }
    return BigInt(v);
  }
  throw new TypeError("expected an integral value");
}

function toNumber(v) {
  if (typeof v === "bigint") return Number(v);
  if (typeof v === "number") return v;
  if (typeof v === "string") {
    const s = v.trim();
    if (!FLOAT_STRING.test(s) && !INT_STRING.test(s)) {
      throw new TypeError("could not convert string to float: " + v);
    }
    return Number(s);
  }
  throw new TypeError("expected a number");
}

// Python's round() on a float: round-half-to-even, exact integer result.
function pyRoundToBigInt(x) {
  if (typeof x === "bigint") return x;
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    // Already integral (covers every |x| >= 2**52); BigInt() is exact here.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    
```

### 10. `lesson` — tag `lesson:invoice_total`

*417 in / 251 out · 6.605s · stop `end_turn`*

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
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16
  input: [3, 1, 2], [3, 1, 2], 9007199254740992.0
    [int_precision] at .total_cents: python=126100789566373902 js=1.261007895663739e+17

Divergence classes actually observed: boundary_precision, int_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["JavaScript numbers are IEEE-754 doubles: integer arithmetic is only exact up to 2^53-1, so any Python int math whose products or sums can exceed that must be translated with BigInt (or a decimal library), not Number.",
 "Multiplication and accumulation amplify magnitude fast — even inputs well below 2^53 can produce out-of-range totals, so choose BigInt based on the worst-case result size, not the size of the inputs.",
 "Once values exceed 2^53, JS also formats them in exponential notation (2.7e+16) instead of full digits; emit exact integers via BigInt#toString() to match Python's textual output."]
```

### 11. `lesson` — tag `lesson:invoice_total`

*415 in / 231 out · 5.844s · stop `end_turn`*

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
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16

Failing cases (one per divergence class):
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16

Divergence classes actually observed: int_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
[
  "JavaScript Numbers are IEEE-754 doubles, so integer arithmetic silently loses precision beyond 2^53-1 while Python ints are arbitrary precision; translate integer math that can exceed that range using BigInt.",
  "When switching to BigInt, keep every operand in the chain as BigInt (literals like 3n, conversions via BigInt(x)) since mixing BigInt and Number throws, and convert back to Number only where the value is provably small.",
  "Large Numbers stringify in exponential form (e.g. 2.7021597764223e+16), so any output that must match Python's exact integer text should be produced from BigInt.toString() rather than from a float."
]
```

### 12. `lesson` — tag `lesson:invoice_total`

*556 in / 262 out · 6.808s · stop `end_turn`*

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
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16
  input: [3, 1, 2], [3, 1, 2], 9007199254740992.0
    [int_precision] at .total_cents: python=126100789566373902 js=1.261007895663739e+17

Failing cases (one per divergence class):
  input: [9007199254740999], [3], 0.0
    [int_precision] at .subtotal_cents: python=27021597764222997 js=2.7021597764223e+16
  input: [3, 1, 2], [3, 1, 2], 9007199254740992.0
    [int_precision] at .total_cents: python=126100789566373902 js=1.261007895663739e+17

Divergence classes actually observed: boundary_precision, int_precision.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["Python ints are arbitrary-precision while JS numbers lose exactness above 2**53; use BigInt for any accumulation (sums, products, price*quantity totals) whose magnitude can exceed Number.MAX_SAFE_INTEGER.",

"Mixing a float parameter into an integer computation in JS silently keeps everything in double precision; convert such inputs to BigInt (e.g. BigInt(Math.trunc(x))) before combining them with exact integer arithmetic.",

"Large JS numbers stringify in exponential form (1.261e+17) whereas Python prints full digits; produce exact integer results as BigInt (or a digit string) so serialized output matches Python's."]
```
