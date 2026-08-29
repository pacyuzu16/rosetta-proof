# Agent trajectory — `diff_lists`

**sync · hard**

> sorted() orders numerically, JS sort() lexicographically; Python sets keep several NaNs, a JS Set collapses them.

Baseline scored **48.3%**, the agent **48.3%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 64 | 46.7% | True |  |
| 1 | adversarial-probe | 132 | 66 | 50.0% | True | 12 proposed inputs added |
| 2 | repair-1 | 132 | 0 | 0.0% | False | rejected: no measured gain |
| 3 | repair-2 | 132 | 0 | 0.0% | False | rejected: no measured gain |
| 4 | stop | 132 | 66 | 50.0% | False | halted: two rounds with no measured gain |

## Every model call, in order

### 1. `baseline` — tag `baseline:diff_lists`

*180 in / 212 out · 6.353s · stop `end_turn`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

```
```

</details>

**It produced:**

```javascript
```javascript
export function diff_lists(a, b) {
    const sa = new Set(a);
    const sb = new Set(b);
    const only_a = [...sa].filter((x) => !sb.has(x));
    const only_b = [...sb].filter((x) => !sa.has(x));
    const both = [...sa].filter((x) => sb.has(x));
    const cmp = (x, y) => (x < y ? -1 : x > y ? 1 : 0);
    return {
        only_a: only_a.sort(cmp),
        only_b: only_b.sort(cmp),
        both: both.sort(cmp),
    };
}
```
```

### 2. `translate` — tag `translate:diff_lists:mem=False`

*418 in / 1012 out · 12.922s · stop `end_turn`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

```
```

</details>

**It produced:**

```javascript
```javascript
function pySet(arr) {
  // Deduplicate using Python-like equality (1 === 1.0, True === 1).
  const seen = new Map();
  for (const x of arr) {
    const key = normKey(x);
    if (!seen.has(key)) seen.set(key, x);
  }
  return seen;
}

function normKey(x) {
  if (typeof x === "boolean") return "n:" + (x ? 1 : 0);
  if (typeof x === "number") return "n:" + x;
  if (typeof x === "bigint") return "n:" + x.toString();
  if (typeof x === "string") return "s:" + x;
  if (x === null) return "null";
  if (x === undefined) return "undef";
  return "o:" + String(x);
}

function isNumberLike(x) {
  return typeof x === "number" || typeof x === "boolean" || typeof x === "bigint";
}

function numVal(x) {
  if (typeof x === "boolean") return x ? 1 : 0;
  if (typeof x === "bigint") return Number(x);
  return x;
}

function pySorted(values) {
  const arr = values.slice();
  arr.sort((a, b) => {
    const an = isNumberLike(a);
    const bn = isNumberLike(b);
    if (an && bn) {
      const x = numVal(a), y = numVal(b);
      if (x < y) return -1;
      if (x > y) return 1;
      return 0;
    }
    if (typeof a === "string" && typeof b === "string") {
      if (a < b) return -1;
      if (a > b) return 1;
      return 0;
    }
    throw new TypeError(
      "'<' not supported between instances of different types"
    );
  });
  return arr;
}

export function diff_lists(a, b) {
  const sa = pySet(a);
  const sb = pySet(b);

  const only_a = [];
  const only_b = [];
  const both = [];

  for (const [k, v] of sa) {
    if (sb.has(k)) both.push(v);
    else only_a.push(v);
  }
  for (const [k, v] of sb) {
    if (!sa.has(k)) only_b.push(v);
  }

  return {
    only_a: pySorted(only_a),
    only_b: pySorted(only_b),
    both: pySorted(both),
  };
}
```
```

### 3. `translate` — tag `translate:diff_lists:mem=True`

*1874 in / 5104 out · 58.158s · stop `end_turn`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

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
9. Python `set`/`dict` iteration order is not JavaScript's: JS Set/Map preserve insertion order while CPython sets of small ints happen to come out ascending — never rely on incidental ordering; sort explicitly (with a numeric comparator) before building the result so no element ends up missing or out of place.
10. JS object keys are coerced to strings, so distinct Python dict keys like 1 and '1' (or 1 and 1.0, True and 1) collapse into one entry and lose elements — use a Map, 
```

</details>

**It produced:**

```javascript
```javascript
// Port of Python's diff_lists to JavaScript.
//
// Python semantics preserved:
//   * set() deduplication using Python equality (1 == 1.0 == True)
//   * first-seen element is the one kept by a set
//   * CPython's set intersection keeps elements from the smaller operand
//   * sorted() raises TypeError for mutually uncomparable types
//   * strings compare by Unicode code point (not UTF-16 code unit)

let __nanCounter = 0;
const __objIds = new WeakMap();
let __objIdCounter = 0;

function __objId(o) {
  let id = __objIds.get(o);
  if (id === undefined) {
    id = __objIdCounter++;
    __objIds.set(o, id);
  }
  return id;
}

function __keyOf(v) {
  const t = typeof v;
  if (t === 'boolean') return 'num:' + (v ? '1' : '0');
  if (t === 'bigint') return 'num:' + v.toString();
  if (t === 'number') {
    if (Number.isNaN(v)) return 'nan:' + (__nanCounter++);
    if (Object.is(v, -0)) return 'num:0';
    if (Number.isInteger(v) && Math.abs(v) < 1e21) return 'num:' + BigInt(v).toString();
    return 'num:' + String(v);
  }
  if (t === 'string') return 'str:' + v;
  if (v === null) return 'none';
  if (v === undefined) return 'undef';
  if (Array.isArray(v)) return 'tuple:[' + v.map(__keyOf).join('\u0000,') + ']';
  return 'obj:' + __objId(v);
}

function __isNumeric(v) {
  const t = typeof v;
  return t === 'number' || t === 'bigint' || t === 'boolean';
}

function __numVal(v) {
  if (typeof v === 'boolean') return v ? 1 : 0;
  return v;
}

function __typeName(v) {
  if (v === null || v === undefined) return 'NoneType';
  const t = typeof v;
  if (t === 'boolean') return 'bool';
  if (t === 'bigint') return 'int';
  if (t === 'number') return Number.isInteger(v) ? 'int' : 'float';
  if (t === 'string') return 'str';
  if (Array.isArray(v)) return 'tuple';
  return 'object';
}

function __codePoints(s) {
  const out = [];
  for (const ch of s) out.push(ch.codePointAt(0));
  return out;
}

function __cmp(x, y) {
  if (__isNumeric(x) && __isNumeric(y)) {
    const a = __numVal(x);
    const b = __numVal(y);
    if (typeof a === 'number' && Number.isNaN(a)) return 0;
    if (typeof b === 'number' && Number.isNaN(b)) return 0;
    if (a < b) return -1;
    if (b < a) return 1;
    return 0;
  }
  if (typeof x === 'string' && typeof y === 'string') {
    const A = __codePoints(x);
    const B = __codePoints(y);
    const n = Math.min(A.length, B.length);
    for (let i = 0; i < n; i++) {
      if (A[i] !== B[i]) return A[i] < B[i] ? -1 : 1;
    }
    i
```

### 4. `adversary` — tag `adversary:diff_lists`

*335 in / 222 out · 6.147s · stop `end_turn`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

```

The generic fuzzer already covers these shapes:
list[int], list[int] (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[[[1,true,1.0],[true,1]],[[0,false,-0.0],[false,0]],[["1",1],[1,"1"]],[[10,9,"a","B"],["b",9]],[[2,1.5,-3,10],[10]],[[9007199254740993,9007199254740992],[9007199254740992]],[[null,0,false,""],[null]],[["é","e\u0301"],["é"]],[["apple","Apple","banana"],["APPLE"]],[[[1,2],[1,2]],[[1,2]]],[[1.0000000000000002,1],[1]],[[-1,-2,"-3",3],["-3",-2]]]
```

### 5. `repair` — tag `repair:diff_lists:r1`

*1370 in / 8000 out · 103.819s · stop `max_tokens`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

```

Your current JavaScript:

```javascript
function pySet(arr) {
  // Deduplicate using Python-like equality (1 === 1.0, True === 1).
  const seen = new Map();
  for (const x of arr) {
    const key = normKey(x);
    if (!seen.has(key)) seen.set(key, x);
  }
  return seen;
}

function normKey(x) {
  if (typeof x === "boolean") return "n:" + (x ? 1 : 0);
  if (typeof x === "number") return "n:" + x;
  if (typeof x === "bigint") return "n:" + x.toString();
  if (typeof x === "string") return "s:" + x;
  if (x === null) return "null";
  if (x === undefined) return "undef";
  return "o:" + String(x);
}

function isNumberLike(x) {
  return typeof x === "number" || typeof x === "boolean" || typeof x === "bigint";
}

function numVal(x) {
  if (typeof x === "boolean") return x ? 1 : 0;
  if (typeof x === "bigint") return Number(x);
  return x;
}

function pySorted(values) {
  const arr = values.slice();
  arr.sort((a, b) => {
    const an = isNumberLike(a);
    const bn = isNumberLike(b);
    if (an && bn) {
      const x = numVal(a), y = numVal(b);
      if (x < y) return -1;
      if (x > y) return 1;
      return 0;
    }
    if (typeof a === "string" && typeof b === "string") {
      if (a < b) return -1;
      if (a > b) return 1;
      return 0;
    }
    throw new TypeError(
      "'<' not supported between instances of different types"
    );
  });
  return arr;
}

export function diff_lists(a, b) {
  const sa = pySet(a);
  const sb = pySet(b);

  const only_a = [];
  const only_b = [];
  const both = [];

  for (const [k, v] of sa) {
    if (sb.has(k)) both.push(v);
    else only_a.push(v);
  }
  for (const [k, v] of sb) {
    if (!sa.has(k)) only_b.push(v);
  }

  return {
    only_a: pySorted(only_a),
    only_b: pySorted(only_b),
    both: pySorted(both),
  };
}
```

Differential testing ran 132 generated inputs. 68 diverged.

Failing cases (one per divergence class):
  input: [9007199254740992, 9007199254740993], [9007199254740992]
    [length] at .only_a: python=len=1 js=len=0
  input: [1, True, 1.0], [True, 1]
    [shape] at .both[0]: python=True js=1.0
  input: [[1, 2], [1, 2]], [[1, 2]]
    [error_vs_value] at <return>: python=raised TypeError js=dict(len=3)
  input: [-290, 251, -554, 682057661119967107, 877], [131069016824033375]
    [int_precision] at .only_a[4]: python=682057661119967107 js=6.820576611199671e+17

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
// Python-faithful port of:
//
//   def diff_lists(a, b):
//       sa, sb = set(a), set(b)
//       return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

let nanCounter = 0;

function typeName(x) {
  if (x === null) return "NoneType";
  if (Array.isArray(x)) return "list";
  if (typeof x === "boolean") return "bool";
  if (typeof x === "bigint") return "int";
  if (typeof x === "number") return Number.isInteger(x) ? "int" : "float";
  if (typeof x === "string") return "str";
  if (typeof x === "object") return "dict";
  return typeof x;
}

// Hash/equality key mirroring Python: 1 == 1.0 == True, -0.0 == 0,
// arbitrarily large ints compare exactly.
function normKey(x) {
  if (typeof x === "boolean") return "n:" + (x ? "1" : "0");
  if (typeof x === "bigint") return "n:" + x.toString();
  if (typeof x === "number") {
    if (Number.isNaN(x)) return "
```

### 6. `repair` — tag `repair:diff_lists:r1`

*2601 in / 8000 out · 100.812s · stop `max_tokens`*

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
def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}

```

Your current JavaScript:

```javascript
// Port of Python's diff_lists to JavaScript.
//
// Python semantics preserved:
//   * set() deduplication using Python equality (1 == 1.0 == True)
//   * first-seen element is the one kept by a set
//   * CPython's set intersection keeps elements from the smaller operand
//   * sorted() raises TypeError for mutually uncomparable types
//   * strings compare by Unicode code point (not UTF-16 code unit)

let __nanCounter = 0;
const __objIds = new WeakMap();
let __objIdCounter = 0;

function __objId(o) {
  let id = __objIds.get(o);
  if (id === undefined) {
    id = __objIdCounter++;
    __objIds.set(o, id);
  }
  return id;
}

function __keyOf(v) {
  const t = typeof v;
  if (t === 'boolean') return 'num:' + (v ? '1' : '0');
  if (t === 'bigint') return 'num:' + v.toString();
  if (t === 'number') {
    if (Number.isNaN(v)) return 'nan:' + (__nanCounter++);
    if (Object.is(v, -0)) return 'num:0';
    if (Number.isInteger(v) && Math.abs(v) < 1e21) return 'num:' + BigInt(v).toString();
    return 'num:' + String(v);
  }
  if (t === 'string') return 'str:' + v;
  if (v === null) return 'none';
  if (v === undefined) return 'undef';
  if (Array.isArray(v)) return 'tuple:[' + v.map(__keyOf).join('\u0000,') + ']';
  return 'obj:' + __objId(v);
}

function __isNumeric(v) {
  const t = typeof v;
  return t === 'number' || t === 'bigint' || t === 'boolean';
}

function __numVal(v) {
  if (typeof v === 'boolean') return v ? 1 : 0;
  return v;
}

function __typeName(v) {
  if (v === null || v === undefined) return 'NoneType';
  const t = typeof v;
  if (t === 'boolean') return 'bool';
  if (t === 'bigint') return 'int';
  if (t === 'number') return Number.isInteger(v) ? 'int' : 'float';
  if (t === 'string') return 'str';
  if (Array.isArray(v)) return 'tuple';
  return 'object';
}

function __codePoints(s) {
  const out = [];
  for (const ch of s) out.push(ch.codePointAt(0));
  return out;
}

function __cmp(x, y) {
  if (__isNumeric(x) && __isNumeric(y)) {
    const a = __numVal(x);
    const b = __numVal(y);
    if (typeof a === 'number' && Number.isNaN(a)) return 0;
    if (typeof b === 'number' && Number.isNaN(b)) return 0;
    if (a < b) return -1;
    if (b < a) return 1;
    return 0;
  }
  if (typeof x === 'string' && typeof y === 'string') {
    const A = __codePoints(x);
    const B = __codePoints(y);
    const n = Math.min(A.length, B.length);
    for (let i = 0; i < n; i++) {
      if (A[i] !== B[i]) return A[i] < B[i] ? -1 : 1;
    }
    if (A.length === B.length) return 0;
    return A.length < B.length ? -1 : 1;
  }
  if (Array.isArray(x) && Array.isArray(y)) {
    const n = Math.min(x.length, y.length);
    for (let i = 0; i < n; i++) {
      const
```

</details>

**It produced:**

```javascript
```javascript
// Port of Python's diff_lists to JavaScript.
//
// Python semantics preserved:
//   * set() deduplication using Python equality (1 == 1.0 == True)
//   * unhashable types (list, dict, set) raise TypeError when put in a set
//   * first-seen element is the one kept by a set
//   * CPython's set intersection keeps elements from the smaller operand
//   * sorted() raises TypeError for mutually uncomparable types
//   * strings compare by Unicode code point (not UTF-16 code unit)

let __nanCounter = 0;
const __objIds = new WeakMap();
let __objIdCounter = 0;

function __objId(o) {
  let id = __objIds.get(o);
  if (id === undefined) {
    id = __objIdCounter++;
    __objIds.set(o, id);
  }
  return id;
}

function __isPlainObject(v) {
  if (v === null || typeof v !== 'object') return false;
  if (Array.isArray(v)) return false;
  if (v instanceof Map || v instanceof Set) return false;
  const proto = Object.getPrototypeOf(v);
  return proto === Object.prototype || proto === null;
}

function __typeName(v) {
  if (v === null || v === undefined) return 'NoneType';
  const t = typeof v;
  if (t === 'boolean') return 'bool';
  if (t === 'bigint') return 'int';
  if (t === 'number') return Number.isInteger(v) ? 'int' : 'float';
  if (t === 'string') return 'str';
  if (Array.isArray(v)) return 'list';
  if (v instanceof Map) return 'dict';
  if (v instanceof Set) return 'set';
  if (__isPlainObject(v)) return 'dict';
  return 'object';
}

// Python: lists, dicts and sets are unhashable, so set(...) raises TypeError.
function __checkHashable(v) {
  if (Array.isArray(v)) {
    throw new TypeError("unhashable type: 'list'");
  }
  if (v instanceof Map || __isPlainObject(v)) {
    throw new TypeError("unhashable type: 'dict'");
  }
  if (v instanceof Set) {
    throw new TypeError("unhashable type: 'set'");
  }
}

function __keyOf(v) {
  __checkHashable(v);
  const t = typeof v;
  if (t === 'boolean') return 'num:' + (v ? '1' : '0');
  if (t === 'bigint') return 'num:' + v.toString();
  if (t === 'number') {
    if (Number.isNaN(v)) return 'nan:' + (__nanCounter++);
    if (Object.is(v, -0)) return 'num:0';
    if (Number.isInteger(v) && Math.abs(v) < 1e21) return 'num:' + BigInt(v).toString();
    return 'num:' + String(v);
  }
  if (t === 'string') return 'str:' + v;
  if (v === null) return 'none';
  if (v === undefined) return 'undef';
  return 'obj:' + __objId(v);
}

function __isNumeric(v) {
  const t = typeof v;
  return t === 'number' || t === 'big
```

### 7. `lesson` — tag `lesson:diff_lists`

*608 in / 269 out · 6.431s · stop `end_turn`*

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
  input: [9007199254740992, 9007199254740993], [9007199254740992]
    [length] at .only_a: python=len=1 js=len=0
  input: [-290, 251, -554, 682057661119967107, 877], [131069016824033375]
    [int_precision] at .only_a[4]: python=682057661119967107 js=6.820576611199671e+17

Failing cases (one per divergence class):
  input: [9007199254740992, 9007199254740993], [9007199254740992]
    [length] at .only_a: python=len=1 js=len=0
  input: [[1, 2], [1, 2]], [[1, 2]]
    [error_vs_value] at <return>: python=raised TypeError js=dict(len=3)
  input: [-290, 251, -554, 682057661119967107, 877], [131069016824033375]
    [int_precision] at .only_a[4]: python=682057661119967107 js=6.820576611199671e+17

Divergence classes actually observed: error_vs_value, int_precision, length.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
[
  "JavaScript numbers are IEEE-754 doubles, so any Python int beyond 2**53 loses precision and distinct values collapse to equal ones; translate integer-valued data with BigInt (or keep the exact decimal string) when inputs may exceed Number.MAX_SAFE_INTEGER.",
  "Set/Map membership in JS keys on numeric value, so two Python ints that differ only above 2**53 become one entry and set-difference results shrink; deduplicate on an exact key (BigInt or string form) to preserve element counts.",
  "Python raises TypeError when unhashable values like lists are put in a set or dict, while JS Set/Map happily stores objects by identity; explicitly detect non-primitive elements and throw the equivalent error instead of silently returning a result."
]
```
