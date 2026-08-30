// Port of Python's diff_lists with Python set/sorted semantics preserved.

function isNumberLike(v) {
  return typeof v === "number" || typeof v === "bigint" || typeof v === "boolean";
}

function hashKey(v) {
  if (v === null || v === undefined) return "N";
  const t = typeof v;
  if (t === "boolean") return "n:" + (v ? "1" : "0");
  if (t === "bigint") return "n:" + v.toString();
  if (t === "number") {
    if (Number.isNaN(v)) return null; // NaN: identity-based in Python, treat as unique
    if (Object.is(v, -0)) return "n:0";
    if (Number.isFinite(v) && Number.isInteger(v)) return "n:" + v.toFixed(0);
    return "n:" + String(v);
  }
  if (t === "string") return "s:" + v;
  if (t === "symbol" || t === "function") return null;
  throw new TypeError("unhashable type");
}

function buildSet(iterable) {
  if (
    iterable === null ||
    iterable === undefined ||
    typeof iterable[Symbol.iterator] !== "function"
  ) {
    throw new TypeError("'" + typeof iterable + "' object is not iterable");
  }
  const map = new Map();
  const unique = [];
  let counter = 0;
  for (const item of iterable) {
    const k = hashKey(item);
    if (k === null) {
      unique.push(["u:" + counter++, item]);
      continue;
    }
    if (!map.has(k)) {
      map.set(k, item);
    }
  }
  const out = new Map();
  for (const [k, v] of map) out.set(k, v);
  for (const [k, v] of unique) out.set(k, v);
  return out;
}

function codePointCompare(a, b) {
  const ia = Array.from(a);
  const ib = Array.from(b);
  const n = Math.min(ia.length, ib.length);
  for (let i = 0; i < n; i++) {
    const ca = ia[i].codePointAt(0);
    const cb = ib[i].codePointAt(0);
    if (ca !== cb) return ca < cb ? -1 : 1;
  }
  if (ia.length === ib.length) return 0;
  return ia.length < ib.length ? -1 : 1;
}

function toBigOrNum(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function pyCompare(a, b) {
  if (isNumberLike(a) && isNumberLike(b)) {
    const x = toBigOrNum(a);
    const y = toBigOrNum(b);
    if (typeof x === "bigint" && typeof y === "bigint") {
      if (x < y) return -1;
      if (x > y) return 1;
      return 0;
    }
    const nx = typeof x === "bigint" ? Number(x) : x;
    const ny = typeof y === "bigint" ? Number(y) : y;
    if (nx < ny) return -1;
    if (nx > ny) return 1;
    return 0;
  }
  if (typeof a === "string" && typeof b === "string") {
    return codePointCompare(a, b);
  }
  const ta = a === null ? "NoneType" : typeof a;
  const tb = b === null ? "NoneType" : typeof b;
  throw new TypeError(
    "'<' not supported between instances of '" + ta + "' and '" + tb + "'"
  );
}

function pySorted(values) {
  const arr = values.slice();
  if (arr.length < 2) return arr;
  // merge sort (stable, deterministic comparison order)
  const merge = (left, right) => {
    const res = [];
    let i = 0;
    let j = 0;
    while (i < left.length && j < right.length) {
      if (pyCompare(right[j], left[i]) < 0) {
        res.push(right[j++]);
      } else {
        res.push(left[i++]);
      }
    }
    while (i < left.length) res.push(left[i++]);
    while (j < right.length) res.push(right[j++]);
    return res;
  };
  const sort = (a) => {
    if (a.length < 2) return a;
    const mid = a.length >> 1;
    return merge(sort(a.slice(0, mid)), sort(a.slice(mid)));
  };
  return sort(arr);
}

export function diff_lists(a, b) {
  const sa = buildSet(a);
  const sb = buildSet(b);

  const onlyA = [];
  const both = [];
  for (const [k, v] of sa) {
    if (sb.has(k)) both.push(v);
    else onlyA.push(v);
  }
  const onlyB = [];
  for (const [k, v] of sb) {
    if (!sa.has(k)) onlyB.push(v);
  }

  return {
    only_a: pySorted(onlyA),
    only_b: pySorted(onlyB),
    both: pySorted(both),
  };
}