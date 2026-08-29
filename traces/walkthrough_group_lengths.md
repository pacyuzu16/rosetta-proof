# Agent trajectory — `group_lengths`

**text processing · medium**

> integer dict keys become strings on a JS object, and len() counts codepoints where .length counts UTF-16 units.

Baseline scored **33.3%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 118 | 1.7% | True |  |
| 1 | adversarial-probe | 132 | 130 | 1.5% | True | 12 proposed inputs added |
| 2 | repair-1 | 132 | 0 | 100.0% | True |  |

## Every model call, in order

### 1. `baseline` — tag `baseline:group_lengths`

*146 in / 92 out · 3.222s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

```
```

</details>

**It produced:**

```javascript
```javascript
export function group_lengths(words) {
    const groups = {};
    for (const w of words) {
        if (!(w.length in groups)) {
            groups[w.length] = [];
        }
        groups[w.length].push(w);
    }
    return groups;
}
```
```

### 2. `translate` — tag `translate:group_lengths:mem=False`

*384 in / 252 out · 5.189s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

```
```

</details>

**It produced:**

```javascript
```javascript
export function group_lengths(words) {
  const groups = new Map();
  for (const w of words) {
    const len = [...w].length;
    if (!groups.has(len)) {
      groups.set(len, []);
    }
    groups.get(len).push(w);
  }
  return groups;
}
```
```

### 3. `translate` — tag `translate:group_lengths:mem=True`

*1164 in / 611 out · 9.083s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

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
```

</details>

**It produced:**

```javascript
```js
function pyLen(x) {
  if (typeof x === 'string') {
    // Python counts Unicode code points, not UTF-16 units
    let n = 0;
    for (const _ of x) n++;
    return n;
  }
  if (Array.isArray(x)) return x.length;
  if (x instanceof Map || x instanceof Set) return x.size;
  if (x !== null && typeof x === 'object') {
    if (typeof x.length === 'number') return x.length;
    if (typeof x.size === 'number') return x.size;
    return Object.keys(x).length;
  }
  throw new TypeError(`object of type '${x === null ? 'NoneType' : typeof x}' has no len()`);
}

export function group_lengths(words) {
  if (words === null || words === undefined ||
      typeof words[Symbol.iterator] !== 'function') {
    throw new TypeError('argument is not iterable');
  }
  const groups = new Map();
  for (const w of words) {
    const k = pyLen(w);
    let bucket = groups.get(k);
    if (bucket === undefined) {
      bucket = [];
      groups.set(k, bucket);
    }
    bucket.push(w);
  }
  return groups;
}
```
```

### 4. `adversary` — tag `adversary:group_lengths`

*297 in / 332 out · 7.004s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

```

The generic fuzzer already covers these shapes:
list[str] (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[[["", "a", "bb", "", "cc"]], [["\ud83d\ude00", "ab", "\u00e9", "e\u0301"]], [["\ud83d\udc69\u200d\ud83d\udc69\u200d\ud83d\udc67", "abcdefgh"]], [["\uff21\uff22", "ab", "\u4e2d\u6587"]], [["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k"]], [["\u0000", "\u007f", "\u00ff", "\uffff"]], [["\ud800", "\udfff", "ab"]], [["x" , "\ud83c\udf0d\ud83c\udf0d", "yyyy"]], [[]], [["  ", "\t\n", "ab", "\u3000\u3000"]], [["\u0301", "a\u0301", "\u00e1", "\uff41"]], [["10", "2", "1", "0", "0.0", "00"]]]
```

### 5. `repair` — tag `repair:group_lengths:r1`

*491 in / 492 out · 8.46s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

```

Your current JavaScript:

```javascript
export function group_lengths(words) {
  const groups = new Map();
  for (const w of words) {
    const len = [...w].length;
    if (!groups.has(len)) {
      groups.set(len, []);
    }
    groups.get(len).push(w);
  }
  return groups;
}
```

Differential testing ran 132 generated inputs. 130 diverged.

Failing cases (one per divergence class):
  input: ['a', 'bb', 'cc', 'ddd']
    [missing_key] at <return>: python=['s:1', 's:2', 's:3'] js=absent

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
export function group_lengths(words) {
  const groups = {};
  for (const w of words) {
    const len = [...w].length;
    if (!Object.prototype.hasOwnProperty.call(groups, len)) {
      groups[len] = [];
    }
    groups[len].push(w);
  }
  return groups;
}
```
```

### 6. `repair` — tag `repair:group_lengths:r1`

*808 in / 732 out · 9.467s · stop `end_turn`*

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
def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups

```

Your current JavaScript:

```javascript
function pyLen(x) {
  if (typeof x === 'string') {
    // Python counts Unicode code points, not UTF-16 units
    let n = 0;
    for (const _ of x) n++;
    return n;
  }
  if (Array.isArray(x)) return x.length;
  if (x instanceof Map || x instanceof Set) return x.size;
  if (x !== null && typeof x === 'object') {
    if (typeof x.length === 'number') return x.length;
    if (typeof x.size === 'number') return x.size;
    return Object.keys(x).length;
  }
  throw new TypeError(`object of type '${x === null ? 'NoneType' : typeof x}' has no len()`);
}

export function group_lengths(words) {
  if (words === null || words === undefined ||
      typeof words[Symbol.iterator] !== 'function') {
    throw new TypeError('argument is not iterable');
  }
  const groups = new Map();
  for (const w of words) {
    const k = pyLen(w);
    let bucket = groups.get(k);
    if (bucket === undefined) {
      bucket = [];
      groups.set(k, bucket);
    }
    bucket.push(w);
  }
  return groups;
}
```

Differential testing ran 132 generated inputs. 130 diverged.

Failing cases (one per divergence class):
  input: ['a', 'bb', 'cc', 'ddd']
    [missing_key] at <return>: python=['s:1', 's:2', 's:3'] js=absent

Return the corrected JavaScript module.
```

</details>

**It produced:**

```javascript
```javascript
function pyLen(x) {
  if (typeof x === 'string') {
    // Python counts Unicode code points, not UTF-16 units
    let n = 0;
    for (const _ of x) n++;
    return n;
  }
  if (Array.isArray(x)) return x.length;
  if (x instanceof Map || x instanceof Set) return x.size;
  if (x !== null && typeof x === 'object') {
    if (typeof x.length === 'number') return x.length;
    if (typeof x.size === 'number') return x.size;
    return Object.keys(x).length;
  }
  throw new TypeError(`object of type '${x === null ? 'NoneType' : typeof x}' has no len()`);
}

export function group_lengths(words) {
  if (words === null || words === undefined ||
      typeof words[Symbol.iterator] !== 'function') {
    throw new TypeError('argument is not iterable');
  }
  const groups = {};
  for (const w of words) {
    const k = pyLen(w);
    if (!Object.prototype.hasOwnProperty.call(groups, k)) {
      groups[k] = [];
    }
    groups[k].push(w);
  }
  return groups;
}
```
```

### 7. `lesson` — tag `lesson:group_lengths`

*417 in / 598 out · 11.552s · stop `end_turn`*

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
  input: ['a', 'bb', 'cc', 'ddd']
    [missing_key] at <return>: python=['s:1', 's:2', 's:3'] js=absent

Failing cases (one per divergence class):
  input: ['a', 'bb', 'cc', 'ddd']
    [missing_key] at <return>: python=['s:1', 's:2', 's:3'] js=absent

Divergence classes actually observed: missing_key.
Write lessons only about these. Do not add general advice about behaviour that was not observed here.

What should a translator remember next time?
```

</details>

**It produced:**

```javascript
["Python `set`/`dict` iteration order is not JavaScript's: JS Set/Map preserve insertion order while CPython sets of small ints happen to come out ascending — never rely on incidental ordering; sort explicitly (with a numeric comparator) before building the result so no element ends up missing or out of place.",
 "JS object keys are coerced to strings, so distinct Python dict keys like 1 and '1' (or 1 and 1.0, True and 1) collapse into one entry and lose elements — use a Map, or key by a type-tagged string such as `${typeof v}:${v}`, to keep them separate.",
 "When the Python code deduplicates before producing output, mirror the exact membership test: Python `in` uses __eq__/__hash__ (1 == 1.0 == True), whereas JS Set uses SameValueZero, so counts and resulting arrays can differ in length."]
```
