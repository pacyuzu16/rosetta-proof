"""The translation corpus.

Twelve functions, each the kind of thing a real system contains. They were
written as idiomatic Python *before* any translation existed and were not
tuned to embarrass JavaScript -- the divergences have to arise from the
languages genuinely disagreeing, or the measurement is worthless.

`why_hard` records, up front, where each function's cross-language seams are.
Writing that down before running anything keeps the eval honest: it is a
prediction, and predictions can be wrong. Several were.
"""

from pathlib import Path
from ..generators import Spec

TASK_DIR = Path(__file__).parent / "tasks"

TASKS = [
    dict(
        id="invoice_total", domain="billing", difficulty="medium",
        spec=Spec("invoice_total", ["list[int]", "list[int]", "float"], budget=120,
                  seeds=[[[1999, 500], [2, 1], 0.0825],
                         [[100], [3], 0.2],
                         [[], [], 0.1],
                         [[2**53 + 7], [3], 0.0],
                         [[125], [1], 0.5],           # round() half-to-even
                         [[10**19, 5], [1, 2], 0.07]],
                  correlate=[[0, 1]]),
        why_hard="round() is half-to-even in Python and half-up in JS; cent "
                 "subtotals climb past 2**53 on realistic B2B invoices.",
    ),
    dict(
        id="paginate", domain="web api", difficulty="easy",
        spec=Spec("paginate", ["int", "int", "int"], budget=120,
                  seeds=[[100, 1, 20], [100, 5, 20], [0, 1, 10],
                         [7, 3, 3], [2**53 + 1, 1, 10]]),
        why_hard="ceiling division via // floors toward negative infinity; "
                 "JS / plus Math.floor agrees only for positives.",
    ),
    dict(
        id="slugify", domain="cms", difficulty="hard",
        spec=Spec("slugify", ["str"], budget=140,
                  seeds=[["Hello, World!"], ["Café Münster"], ["  --leading--  "],
                         ["İstanbul"], ["ﬁre ﬂy"], ["日本語 title"], ["🎉 party 🎉"]]),
        why_hard="str.isalnum() accepts every Unicode letter and digit, so a "
                 "/[a-z0-9]/ translation silently deletes non-Latin titles. "
                 "Turkish dotted I lowercases differently.",
    ),
    dict(
        id="median", domain="analytics", difficulty="medium",
        spec=Spec("median", ["list[float]"], budget=120,
                  seeds=[[[1.0, 3.0, 2.0]], [[1.0, 2.0]], [[5.0]],
                         [[10.0, 9.0, 1.0, 100.0]], [[float("nan"), 1.0, 2.0]]]),
        why_hard="Array.prototype.sort() is lexicographic by default: "
                 "[10, 9, 1] sorts to [1, 10, 9].",
    ),
    dict(
        id="group_lengths", domain="text processing", difficulty="medium",
        spec=Spec("group_lengths", ["list[str]"], budget=120,
                  seeds=[[["a", "bb", "cc", "ddd"]], [[]], [["", "x"]],
                         [["\U0001D11E", "ab"]], [["café", "café"]]]),
        why_hard="integer dict keys become strings on a JS object, and len() "
                 "counts codepoints where .length counts UTF-16 units.",
    ),
    dict(
        id="truncate_words", domain="ui", difficulty="hard",
        spec=Spec("truncate_words", ["str", "int"], budget=140,
                  seeds=[["the quick brown fox", 10], ["short", 50],
                         ["👨‍👩‍👧 family time", 4],
                         ["no_spaces_at_all_here", 5], ["  padded  text  ", 8]]),
        why_hard="slicing by UTF-16 unit can cut an astral character in half "
                 "and emit a lone surrogate; rstrip() trims more than \\s does.",
    ),
    dict(
        id="histogram", domain="analytics", difficulty="hard",
        spec=Spec("histogram", ["list[float]", "int"], budget=140,
                  seeds=[[[1.0, 2.0, 3.0, 4.0], 2], [[-5.0, 0.0, 5.0], 3],
                         [[1.0], 4], [[], 3], [[0.1, 0.2, 0.3], 3],
                         [[float("nan"), 1.0], 2]]),
        why_hard="int() truncates toward zero while Math.floor goes toward "
                 "negative infinity, so negative values land one bucket off.",
    ),
    dict(
        id="compound_interest", domain="finance", difficulty="medium",
        spec=Spec("compound_interest", ["int", "int", "int"], budget=120,
                  seeds=[[100000, 500, 12], [100000, 500, 120],
                         [1, 10000, 60], [10**12, 750, 200], [0, 500, 10]]),
        why_hard="integer cents compounded for years exceed 2**53; every "
                 "later period then compounds a rounding error.",
    ),
    dict(
        id="diff_lists", domain="sync", difficulty="hard",
        spec=Spec("diff_lists", ["list[int]", "list[int]"], budget=120,
                  seeds=[[[1, 2, 3], [2, 3, 4]], [[], [1]], [[1, 1, 2], [1]],
                         [[10, 9, 1], [9]], [[2**53, 2**53 + 1], [2**53]]]),
        why_hard="sorted() orders numerically, JS sort() lexicographically; "
                 "Python sets keep several NaNs, a JS Set collapses them.",
    ),
    dict(
        id="rank_scores", domain="leaderboard", difficulty="brutal",
        spec=Spec("rank_scores", ["list[str]", "list[float]"], budget=160,
                  seeds=[[["ana", "bo", "cy"], [10.0, 20.0, 10.0]],
                         [["a", "b"], [1.0, 1.0]],
                         [["x", "y", "z"], [0.0, -0.0, 1.0]],
                         [["Ana", "ana", "ANA"], [5.0, 5.0, 5.0]],
                         [["p", "q"], [float("nan"), 1.0]],
                         [[], []]],
                  correlate=[[0, 1]]),
        why_hard="THE BRUTAL ONE. Stable sort on a compound key, tie detection "
                 "by float equality where 0.0 == -0.0, and string ordering that "
                 "differs between Python codepoint order and JS UTF-16 order.",
    ),
    dict(
        id="parse_csv_row", domain="data import", difficulty="hard",
        spec=Spec("parse_csv_row", ["str"], budget=140,
                  seeds=[['a,b,c'], ['"a,b",c'], ['"say ""hi""",x'],
                         ['unterminated "quote'], [''], ['a,,b'],
                         ['"\U0001D11E",x']]),
        why_hard="character-by-character indexing walks UTF-16 units in JS, so "
                 "an astral character inside a quoted field splits in two.",
    ),
    dict(
        id="normalize_ws", domain="text processing", difficulty="medium",
        spec=Spec("normalize_ws", ["str"], budget=120,
                  seeds=[["  a  b  "], ["a\tb\nc"], [""], ["   "],
                         ["a\x85b"], ["a\xa0b"], ["a b"], ["a\x1fb"]]),
        why_hard="str.split() treats U+0085 and U+001C-1F as whitespace; the "
                 "JS \\s class does not, so those rows silently stop splitting.",
    ),
]

BY_ID = {t["id"]: t for t in TASKS}


def task_path(task_id: str) -> Path:
    return TASK_DIR / f"{task_id}.py"


def source_of(task_id: str) -> str:
    return task_path(task_id).read_text(encoding="utf-8")
