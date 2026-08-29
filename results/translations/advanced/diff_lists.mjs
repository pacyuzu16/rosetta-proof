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