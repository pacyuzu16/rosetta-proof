# Agent trajectory — `parse_csv_row`

**data import · hard**

> character-by-character indexing walks UTF-16 units in JS, so an astral character inside a quoted field splits in two.

Baseline scored **100.0%**, the agent **100.0%**.

## Round-by-round outcome

| # | action | cases | divergent | equivalence | accepted | note |
|---|---|---|---|---|---|---|
| 0 | translate | 140 | 0 | 100.0% | True |  |
| 1 | adversarial-probe | 152 | 0 | 100.0% | True | 12 proposed inputs added |

## Every model call, in order

### 1. `baseline` — tag `baseline:parse_csv_row`

*358 in / 319 out · 4.922s · stop `end_turn`*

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
def parse_csv_row(line):
    """Split one CSV row, honouring double-quoted fields and "" escapes."""
    fields, cur, in_quotes, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                cur.append(ch)
        elif ch == '"':
            in_quotes = True
        elif ch == ",":
            fields.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if in_quotes:
        raise ValueError("unterminated quoted field")
    fields.append("".join(cur))
    return fields

```
```

</details>

**It produced:**

```javascript
```javascript
export function parse_csv_row(line) {
    const fields = [];
    let cur = [];
    let in_quotes = false;
    let i = 0;
    while (i < line.length) {
        const ch = line[i];
        if (in_quotes) {
            if (ch === '"') {
                if (i + 1 < line.length && line[i + 1] === '"') {
                    cur.push('"');
                    i += 2;
                    continue;
                }
                in_quotes = false;
            } else {
                cur.push(ch);
            }
        } else if (ch === '"') {
            in_quotes = true;
        } else if (ch === ",") {
            fields.push(cur.join(""));
            cur = [];
        } else {
            cur.push(ch);
        }
        i += 1;
    }
    if (in_quotes) {
        throw new Error("unterminated quoted field");
    }
    fields.push(cur.join(""));
    return fields;
}
```
```

### 2. `translate` — tag `translate:parse_csv_row:mem=False`

*596 in / 495 out · 7.375s · stop `end_turn`*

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
def parse_csv_row(line):
    """Split one CSV row, honouring double-quoted fields and "" escapes."""
    fields, cur, in_quotes, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                cur.append(ch)
        elif ch == '"':
            in_quotes = True
        elif ch == ",":
            fields.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if in_quotes:
        raise ValueError("unterminated quoted field")
    fields.append("".join(cur))
    return fields

```
```

</details>

**It produced:**

```javascript
```javascript
export function parse_csv_row(line) {
    const chars = Array.from(line);
    const fields = [];
    let cur = [];
    let in_quotes = false;
    let i = 0;
    const n = chars.length;
    while (i < n) {
        const ch = chars[i];
        if (in_quotes) {
            if (ch === '"') {
                if (i + 1 < n && chars[i + 1] === '"') {
                    cur.push('"');
                    i += 2;
                    continue;
                }
                in_quotes = false;
            } else {
                cur.push(ch);
            }
        } else if (ch === '"') {
            in_quotes = true;
        } else if (ch === ",") {
            fields.push(cur.join(""));
            cur = [];
        } else {
            cur.push(ch);
        }
        i += 1;
    }
    if (in_quotes) {
        throw new Error("unterminated quoted field");
    }
    fields.push(cur.join(""));
    return fields;
}
```
```

### 3. `translate` — tag `translate:parse_csv_row:mem=True`

*2314 in / 695 out · 9.632s · stop `end_turn`*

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
def parse_csv_row(line):
    """Split one CSV row, honouring double-quoted fields and "" escapes."""
    fields, cur, in_quotes, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                cur.append(ch)
        elif ch == '"':
            in_quotes = True
        elif ch == ",":
            fields.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if in_quotes:
        raise ValueError("unterminated quoted field")
    fields.append("".join(cur))
    return fields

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
8. Beware that precision loss can enter at parse time too: an oversized integer literal or JSON.parse of a big number is al
```

</details>

**It produced:**

```javascript
```js
export function parse_csv_row(line) {
  if (typeof line !== "string") {
    throw new TypeError("object of type '" + typeof line + "' has no len()");
  }
  const chars = Array.from(line);
  const fields = [];
  let cur = [];
  let in_quotes = false;
  let i = 0;
  const n = chars.length;
  while (i < n) {
    const ch = chars[i];
    if (in_quotes) {
      if (ch === '"') {
        if (i + 1 < n && chars[i + 1] === '"') {
          cur.push('"');
          i += 2;
          continue;
        }
        in_quotes = false;
      } else {
        cur.push(ch);
      }
    } else if (ch === '"') {
      in_quotes = true;
    } else if (ch === ",") {
      fields.push(cur.join(""));
      cur = [];
    } else {
      cur.push(ch);
    }
    i += 1;
  }
  if (in_quotes) {
    throw new Error("unterminated quoted field");
  }
  fields.push(cur.join(""));
  return fields;
}
```
```

### 4. `adversary` — tag `adversary:parse_csv_row`

*506 in / 146 out · 5.203s · stop `end_turn`*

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
def parse_csv_row(line):
    """Split one CSV row, honouring double-quoted fields and "" escapes."""
    fields, cur, in_quotes, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                cur.append(ch)
        elif ch == '"':
            in_quotes = True
        elif ch == ",":
            fields.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if in_quotes:
        raise ValueError("unterminated quoted field")
    fields.append("".join(cur))
    return fields

```

The generic fuzzer already covers these shapes:
str (boundaries, empties, unicode, 2**53)

Propose up to 12 additional argument lists targeting this function's specific
logic. JSON array only.
```

</details>

**It produced:**

```javascript
[["\"\""],["\"\"\"\""],["a,\"b\"\"c\",d"],["\"unterminated"],[""],[","],["\"\","],["a\"b\"c"],["\"a\"b\"c\""],["\"a,b\",\"\",c,"],["\ud83d\ude00,\"\ud83d\ude00\"\"x\""],["\"line1\nline2\",\"tab\there\""]]
```
