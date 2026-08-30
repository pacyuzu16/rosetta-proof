// Port of Python's diff_lists to JavaScript.
//
// Python semantics preserved:
//   * set() deduplication uses value equality where True == 1 == 1.0,
//     and keeps the first-inserted representative.
//   * sorted() raises TypeError for unorderable mixed types.
//   * str comparison is by Unicode code point (not UTF-16 code unit).

function _isNumeric(v) {
  return typeof v === "number" || typeof v === "bigint" || typeof v === "boolean";
}

function _numKey(v) {
  if (typeof v === "boolean") return "n:" + (v ? "1" : "0");
  if (typeof v === "bigint") return "n:" + v.toString();
  // number
  if (Number.isNaN(v)) return "n:nan";
  if (v === Infinity) return "n:inf";
  if (v === -Infinity) return "n:-inf";
  if (Number.isInteger(v)) {
    // exact integer identity (1.0 hashes/compares equal to 1)
    return "n:" + BigInt(v).toString();
  }
  // Non-integral float: compare equal only to the same float value.
  // If it happens to equal a huge integer it is already integral above.
  return "n:" + String(v);
}

function _key(v) {
  if (v === null) return "None";
  if (v === undefined) return "undefined";
  if (_isNumeric(v)) return _numKey(v);
  if (typeof v === "string") return "s:" + v;
  if (typeof v === "symbol") return v;
  return v; // objects: identity semantics via Map
}

function _iterate(x) {
  if (x === null || x === undefined) {
    throw new TypeError("'" + (x === null ? "NoneType" : "undefined") + "' object is not iterable");
  }
  if (typeof x === "string") return Array.from(x); // code points, like Python
  if (typeof x[Symbol.iterator] === "function") return Array.from(x);
  throw new TypeError("object is not iterable");
}

// Build an ordered "set": Map from key -> first-seen value.
function _toSet(x) {
  const m = new Map();
  for (const v of _iterate(x)) {
    const k = _key(v);
    if (!m.has(k)) m.set(k, v);
  }
  return m;
}

function _cat(v) {
  if (_isNumeric(v)) return 0;
  if (typeof v === "string") return 1;
  return 2;
}

function _typeName(v) {
  if (v === null) return "NoneType";
  if (typeof v === "boolean") return "bool";
  if (typeof v === "bigint") return "int";
  if (typeof v === "number") return Number.isInteger(v) ? "int" : "float";
  if (typeof v === "string") return "str";
  if (Array.isArray(v)) return "list";
  return typeof v;
}

function _cmpStr(a, b) {
  if (a === b) return 0;
  const A = Array.from(a);
  const B = Array.from(b);
  const n = Math.min(A.length, B.length);
  for (let i = 0; i < n; i++) {
    const x = A[i].codePointAt(0);
    const y = B[i].codePointAt(0);
    if (x !== y) return x < y ? -1 : 1;
  }
  if (A.length === B.length) return 0;
  return A.length < B.length ? -1 : 1;
}

function _cmp(x, y) {
  const cx = _cat(x);
  const cy = _cat(y);
  if (cx !== cy || cx === 2) {
    throw new TypeError(
      "'<' not supported between instances of '" + _typeName(x) + "' and '" + _typeName(y) + "'"
    );
  }
  if (cx === 1) return _cmpStr(x, y);
  const a = typeof x === "boolean" ? (x ? 1 : 0) : x;
  const b = typeof y === "boolean" ? (y ? 1 : 0) : y;
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function _sorted(values) {
  const arr = values.slice();
  if (arr.length <= 1) return arr; // Python never compares a single element
  arr.sort(_cmp); // Array#sort is stable, like Python's sorted
  return arr;
}

export function diff_lists(a, b) {
  const sa = _toSet(a);
  const sb = _toSet(b);

  const onlyA = [];
  const onlyB = [];
  const both = [];

  for (const [k, v] of sa) {
    if (sb.has(k)) both.push(v);
    else onlyA.push(v);
  }
  for (const [k, v] of sb) {
    if (!sa.has(k)) onlyB.push(v);
  }

  return {
    only_a: _sorted(onlyA),
    only_b: _sorted(onlyB),
    both: _sorted(both),
  };
}

export default diff_lists;