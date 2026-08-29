# The equivalence relation

The hard part of this project is not translating code. It is answering
**"are these two outputs the same?"** across two type systems, in a way that is
strict enough to catch a `-0.0` and lenient enough not to drown you in noise.

This document is that answer, written down so it can be argued with.

## Why it cannot be a diff

Serialise both results to JSON and compare, and a *correct* translation fails
almost everywhere. Python tuples arrive as arrays. `int` 5 and `float` 5.0 are
one number in JavaScript. `None` may land as `null` or `undefined`. Dict key
order shifts. Every one of those is the target language having no equivalent
construct — not a bug.

Report them as failures and the tool is worthless, because the real bugs are
buried. Ignore differences too broadly and the tool is worse than worthless,
because it certifies broken code.

## Two modes, and why both exist

**`pragmatic`** (default) tolerates differences the target language forces, and
records each as a *note* rather than a failure:

| Softened | Rationale |
|---|---|
| `tuple` ↔ `list` | JavaScript has no tuple |
| `None` ↔ `undefined` | both are "absent"; JS has two spellings |
| `int` ↔ integral `float` | JS has one number type |
| dict key order | insertion order is preserved by both, but is not semantic here |
| set order | sets are unordered by definition |
| non-string dict keys coerced to strings | JS object keys are strings |
| `Error` where Python raises `ValueError` | JS has no counterpart for most Python exception types |

**`strict`** counts every one of them as a divergence.

Keeping both is the point. `strict` measures how much of the "equivalent"
verdict rests on our own leniency. Any reader who suspects the pragmatic rules
are doing the heavy lifting can run `strict` and find out, rather than taking
our word for it.

## What is never softened

Sixteen classes, each kept separate because **the class is what tells the
repair agent what to actually fix**. "Use BigInt" and "reorder your arithmetic"
are different repairs for what a plain diff calls one failure.

| Class | Meaning |
|---|---|
| `int_precision` | a JS double silently rounded a Python integer |
| `boundary_precision` | the same, but the *input* was already past 2⁵³ — see below |
| `numeric_value` | genuinely different numbers |
| `float_epsilon` | equal to ~1e-9; usually accumulation order |
| `sign_of_zero` | `-0.0` vs `0.0` — `1/-0.0` is `-Infinity` |
| `nan_mismatch` | NaN on one side only |
| `dict_key_collision` | distinct Python keys collapsed into one JS key |
| `missing_key` / `extra_key` | mapping or set contents differ |
| `length` | container sizes differ |
| `shape` | container kinds genuinely differ |
| `string_value` | strings differ |
| `unicode_normalization` | equal only after NFC |
| `bytes_value` | byte content differs |
| `error_vs_value` | one threw, the other returned |
| `error_type` | both threw, incompatible kinds |
| `import_error` | a module would not load — infrastructure, not semantics |

## Boundary loss is not a translation failure

The subtlest rule, and the one that cost the most to learn.

A Python integer above 2⁵³ cannot be represented as a JavaScript number. When
such a value is passed *in*, it is destroyed before the translated function
executes. The function then computes correctly on a different number.

Blaming the translation for that is wrong, and it is not a harmless kind of
wrong: on `diff_lists` it drove the repair agent to rewrite 130 lines of
already-correct CPython set emulation, twice, producing modules that would not
load. See CHANGELOG Stage 10.

So a divergence classed `int_precision` whose *inputs* already exceeded 2⁵³ is
reclassified `boundary_precision` and reported on its own row — never folded
into either arm's score. It affects both arms identically, so separating it
narrows the measured gap rather than widening it.

One case is deliberately left uncorrected: `9007199254740992` and
`9007199254740993` are distinct Python integers that collapse to a single JS
number, so a set deduplicates them and a length differs. It surfaces as
`length`, not `int_precision`, and it stays counted. An exclusion rule that
grows until nothing fails has stopped being a measurement.

## Numbers are compared exactly

Floats cross the wire as their exact IEEE-754 bits and are compared as
`Fraction`s, not with `==` on reconstructed doubles. NaN's payload bits are
canonicalised, because they differ between engines and carry no meaning here.
Python integers cross as decimal strings, because they are unbounded.

## Errors

Both sides raising counts as equivalent when the *intent* matches. Python and
JavaScript name the same failure differently — `ZeroDivisionError` against
`RangeError`, `KeyError` against `ReferenceError` — so a small family table maps
them. A bare `Error` matches any Python exception in pragmatic mode, since that
is what a careful translator throws when no counterpart exists.

Import-time failures are excluded from this entirely. Two modules that both
fail to load are not agreeing about anything, and scoring them as equivalent
once reported a missing file as a flawless translation.
