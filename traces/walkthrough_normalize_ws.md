# Agent trajectory — `normalize_ws`

**text processing · medium**

> str.split() treats U+0085 and U+001C-1F as whitespace; the JS \s class does not, so those rows silently stop splitting.

Baseline scored **98.3%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 120 | 0 | 100.0% | True |  |
| 1 | adversarial-probe | 132 | 0 | 100.0% | True | 12 proposed inputs added |

## Every model call, in order

### 1. `baseline` — tag `baseline:normalize_ws`

*123 in / 296 out · 5.055s · stop `end_turn`*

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
def normalize_ws(text):
    """Collapse every run of whitespace to a single space and trim the ends."""
    return " ".join(text.split())

```
```

</details>

**It produced:**

```javascript
```javascript
export function normalizeWs(text) {
  // Collapse every run of whitespace to a single space and trim the ends.
  const trimmed = text.trim();
  return trimmed === "" ? "" : trimmed.split(/\s+/).join(" ");
}

export { normalizeWs as normalize_ws };
```
```

### 2. `translate` — tag `translate:normalize_ws:mem=False`

*361 in / 665 out · 10.606s · stop `end_turn`*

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
def normalize_ws(text):
    """Collapse every run of whitespace to a single space and trim the ends."""
    return " ".join(text.split())

```
```

</details>

**It produced:**

```javascript
```javascript
const PY_WS = "\\t\\n\\x0b\\f\\r\\x1c\\x1d\\x1e\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const _wsRun = new RegExp("[" + PY_WS + "]+", "g");
const _wsEdge = new RegExp("^[" + PY_WS + "]+|[" + PY_WS + "]+$", "g");

export function normalize_ws(text) {
  return text.replace(_wsEdge, "").replace(_wsRun, " ");
}
```
```

### 3. `translate` — tag `translate:normalize_ws:mem=True`

*2079 in / 714 out · 9.225s · stop `end_turn`*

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
def normalize_ws(text):
    """Collapse every run of whitespace to a single space and trim the ends."""
    return " ".join(text.split())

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
10. JS object keys are coerced to strings, so distinct Python dict keys like 1 and '1' (or 1 and 1.0, True and 1) collapse into one entry and lose elements — use a Map, or key by a type-tagged string such as `${typeof v}:${v}`, to keep them separate.
11. Wh
```

</details>

**It produced:**

```javascript
```js
const WS = "[\\t\\n\\u000b\\f\\r \\u001c-\\u001f\\u0085\\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000]";
const WS_RUN = new RegExp(WS + "+", "g");
const WS_EDGE = new RegExp("^(?:" + WS + ")+|(?:" + WS + ")+$", "g");

export function normalize_ws(text) {
  if (typeof text !== "string") {
    throw new TypeError(
      "'" + (text === null ? "NoneType" : typeof text) + "' object has no attribute 'split'"
    );
  }
  const trimmed = text.replace(WS_EDGE, "");
  if (trimmed === "") return "";
  return trimmed.replace(WS_RUN, " ");
}
```
```

### 4. `adversary` — tag `adversary:normalize_ws`

*271 in / 422 out · 7.143s · stop `end_turn`*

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
def normalize_ws(text):
    """Collapse every run of whitespace to a single space and trim the ends."""
    return " ".join(text.split())

```

The generic fuzzer already covers these shapes:
str (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[["a\u001cb"],["a\u001db\u001ec\u001fd"],["a\u0085b"],["\u0085"],["a\ufeffb"],["\ufeff  x  \ufeff"],["a\u000bb\u000cc"],["a\u00a0b"],["\u1680a\u2000b\u3000c"],["a\u2028b\u2029c"],["\u200ba\u200bb"],["  \u001c\u0085\ufeff\u00a0  "]]
```
