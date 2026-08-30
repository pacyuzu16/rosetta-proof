# Agent trajectory — `truncate_words`

**ui · hard**

> slicing by UTF-16 unit can cut an astral character in half and emit a lone surrogate; rstrip() trims more than \s does.

Baseline scored **0.0%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 140 | 0 | 100.0% | True |  |
| 1 | adversarial-probe | 152 | 0 | 100.0% | True | 12 proposed inputs added |

## Every model call, in order

_The response cache holds calls from every arm that ran, so both the memory-enabled and ablation variants of a translation appear here. The `mem=` suffix on a tag distinguishes them._

### 1. `baseline` — tag `baseline:truncate_words`

*212 in / 476 out · 6.516s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

```
```

</details>

**It produced:**

```javascript
```javascript
export function truncateWords(text, maxChars) {
  /**
   * Trim to maxChars without splitting a word, adding an ellipsis if cut.
   */
  if (maxChars <= 0) {
    return "";
  }
  if (text.length <= maxChars) {
    return text;
  }
  let cut = text.slice(0, maxChars);
  if (cut.includes(" ")) {
    cut = cut.slice(0, cut.lastIndexOf(" "));
  }
  return cut.trimEnd() + "…";
}
```

Note: the original function name in Python is `truncate_words`. If you need the exact original name exported:

```javascript
export function truncate_words(text, max_chars) {
  if (max_chars <= 0) {
    return "";
  }
  if (text.length <= max_chars) {
    return text;
  }
  let cut = text.slice(0, max_chars);
  if (cut.includes(" ")) {
    cut = cut.slice(0, cut.lastIndexOf(" "));
  }
  return cut.trimEnd() + "…";
}
```
```

### 2. `translate` — tag `translate:truncate_words:mem=False`

*450 in / 1068 out · 16.646s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

```
```

</details>

**It produced:**

```javascript
```javascript
const PY_WS = "\t\n\r\x0b\x0c \x1c\x1d\x1e\x1f\x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000";

function rstrip(s) {
  const chars = Array.from(s);
  let end = chars.length;
  while (end > 0 && PY_WS.indexOf(chars[end - 1]) !== -1) {
    end--;
  }
  return chars.slice(0, end).join("");
}

export function truncate_words(text, max_chars) {
  if (max_chars <= 0) {
    return "";
  }
  const chars = Array.from(text);
  if (chars.length <= max_chars) {
    return text;
  }
  let cut = chars.slice(0, max_chars);
  let lastSpace = -1;
  for (let i = cut.length - 1; i >= 0; i--) {
    if (cut[i] === " ") {
      lastSpace = i;
      break;
    }
  }
  if (lastSpace !== -1) {
    cut = cut.slice(0, lastSpace);
  }
  return rstrip(cut.join("")) + "\u2026";
}
```
```

### 3. `translate` — tag `translate:truncate_words:mem=True`

*1315 in / 1306 out · 15.437s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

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
9. Comparisons, equality checks and min/max over large integers can give wrong results in JS because distinct Python ints collapse to the same double; do such comparisons in BigInt to preserve Python's exact-integer semantics.
```

</details>

**It produced:**

```javascript
```javascript
const PY_SPACE = new Set([
  "\t", "\n", "\v", "\f", "\r", " ",
  "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\xa0",
  "\u1680",
  "\u2000", "\u2001", "\u2002", "\u2003", "\u2004", "\u2005",
  "\u2006", "\u2007", "\u2008", "\u2009", "\u200a",
  "\u2028", "\u2029", "\u202f", "\u205f", "\u3000",
]);

function pyRstrip(chars) {
  let end = chars.length;
  while (end > 0 && PY_SPACE.has(chars[end - 1])) end--;
  return chars.slice(0, end);
}

export function truncate_words(text, max_chars) {
  let n;
  if (typeof max_chars === "boolean") {
    n = max_chars ? 1 : 0;
  } else if (typeof max_chars === "bigint") {
    n = max_chars;
  } else if (typeof max_chars === "number") {
    n = max_chars;
  } else {
    throw new TypeError("'<=' not supported between instances of given types");
  }

  if (n <= 0) return "";

  if (typeof text !== "string") {
    throw new TypeError("object of type has no len()");
  }

  const chars = Array.from(text);
  const len = chars.length;

  if (len <= n) return text;

  if (typeof n === "number" && !Number.isInteger(n)) {
    throw new TypeError("slice indices must be integers or None");
  }

  const limit = Number(n);
  let cut = chars.slice(0, limit);

  let lastSpace = -1;
  for (let i = cut.length - 1; i >= 0; i--) {
    if (cut[i] === " ") { lastSpace = i; break; }
  }
  if (lastSpace !== -1) {
    cut = cut.slice(0, lastSpace);
  }

  return pyRstrip(cut).join("") + "\u2026";
}
```
```

### 4. `translate` — tag `translate:truncate_words:mem=True`

*987 in / 960 out · 12.675s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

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
const PY_WS = "\t\n\v\f\r \u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000";

function rstripPy(s) {
  let i = s.length;
  while (i > 0 && PY_WS.indexOf(s[i - 1]) !== -1) i--;
  return s.slice(0, i);
}

export function truncate_words(text, max_chars) {
  if (max_chars <= 0) return "";
  const chars = Array.from(text);
  const len = chars.length;
  if (len <= max_chars) return text;
  // max_chars < len here, so it is safely representable as a Number
  const n = Number(max_chars);
  let cut = chars.slice(0, n);
  const idx = cut.lastIndexOf(" ");
  if (idx !== -1) {
    cut = cut.slice(0, idx);
  }
  return rstripPy(cut.join("")) + "\u2026";
}
```
```

### 5. `translate` — tag `translate:truncate_words:mem=True`

*1522 in / 1852 out · 21.388s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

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
10. JS object keys are coerced to strings, so distinct Python dict keys l
```

</details>

**It produced:**

```javascript
```js
const PY_WS = new Set([
  "\u0009", "\u000a", "\u000b", "\u000c", "\u000d",
  "\u001c", "\u001d", "\u001e", "\u001f",
  "\u0020", "\u0085", "\u00a0", "\u1680",
  "\u2000", "\u2001", "\u2002", "\u2003", "\u2004", "\u2005",
  "\u2006", "\u2007", "\u2008", "\u2009", "\u200a",
  "\u2028", "\u2029", "\u202f", "\u205f", "\u3000",
]);

function pyRstrip(chars) {
  let end = chars.length;
  while (end > 0 && PY_WS.has(chars[end - 1])) end--;
  return chars.slice(0, end);
}

export function truncate_words(text, max_chars) {
  if (typeof text !== "string") {
    throw new TypeError("object of type '" + typeof text + "' has no len()");
  }
  if (
    !(typeof max_chars === "number" || typeof max_chars === "bigint") ||
    (typeof max_chars === "number" && Number.isNaN(max_chars) === false && false)
  ) {
    throw new TypeError(
      "'<=' not supported between instances of '" + typeof max_chars + "' and 'int'"
    );
  }

  if (max_chars <= 0) {
    return "";
  }

  const chars = Array.from(text);
  const n = chars.length;

  if (n <= max_chars) {
    return text;
  }

  if (typeof max_chars === "number" && !Number.isInteger(max_chars)) {
    throw new TypeError("slice indices must be integers or None");
  }

  const k = Number(max_chars);
  let cut = chars.slice(0, k);

  const idx = cut.lastIndexOf(" ");
  if (idx !== -1) {
    cut = cut.slice(0, idx);
  }

  return pyRstrip(cut).join("") + "\u2026";
}
```
```

### 6. `translate` — tag `translate:truncate_words:mem=True`

*1241 in / 1195 out · 14.684s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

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
9. Python's `set`/`dict` deduplicate and preserve insertion order for keys; emulate with `Set`/`Map` (whose iteration order is insertion order) rather than plain objects, whose numeric-looking keys get reordered and can drop expected entries.
```

</details>

**It produced:**

```javascript
```js
const PY_SPACE = new Set([
  0x09, 0x0a, 0x0b, 0x0c, 0x0d,
  0x1c, 0x1d, 0x1e, 0x1f,
  0x20, 0x85, 0xa0,
  0x1680,
  0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007,
  0x2008, 0x2009, 0x200a,
  0x2028, 0x2029, 0x202f, 0x205f, 0x3000,
]);

function rstripPy(chars) {
  let end = chars.length;
  while (end > 0) {
    const cp = chars[end - 1].codePointAt(0);
    if (PY_SPACE.has(cp)) end -= 1;
    else break;
  }
  return chars.slice(0, end);
}

export function truncate_words(text, max_chars) {
  if (typeof text !== "string") {
    throw new TypeError("text must be a string");
  }
  if (typeof max_chars !== "number" || Number.isNaN(max_chars)) {
    throw new TypeError("max_chars must be a number");
  }
  if (max_chars <= 0) {
    return "";
  }
  const chars = Array.from(text);
  if (chars.length <= max_chars) {
    return text;
  }
  if (!Number.isInteger(max_chars)) {
    throw new TypeError("slice indices must be integers");
  }
  let cut = chars.slice(0, max_chars);
  const idx = cut.lastIndexOf(" ");
  if (idx !== -1) {
    cut = cut.slice(0, idx);
  }
  return rstripPy(cut).join("") + "\u2026";
}
```
```

### 7. `adversary` — tag `adversary:truncate_words`

*362 in / 196 out · 5.873s · stop `end_turn`*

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
def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"

```

The generic fuzzer already covers these shapes:
str, int (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[
  ["hello world", 11],
  ["hello world", 10],
  ["hello  world", 7],
  ["   leading spaces here", 5],
  ["nospacesatallinthisstring", 10],
  ["a b", 2],
  [" abc", 1],
  ["日本語のテキストです ここで切る", 5],
  ["café naïve résumé", 8],
  ["👍👍👍 emoji test string", 5],
  ["e\u0301cole ferme\u0301e maintenant", 9],
  ["word\ttab\nnewline separated", 10]
]
```
