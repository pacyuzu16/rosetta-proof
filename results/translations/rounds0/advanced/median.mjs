function isNum(x) {
  return typeof x === "number" || typeof x === "bigint" || typeof x === "boolean";
}

function toNumeric(x) {
  if (typeof x === "boolean") return x ? 1 : 0;
  return x;
}

function codePointCompare(a, b) {
  const A = Array.from(a);
  const B = Array.from(b);
  const n = Math.min(A.length, B.length);
  for (let i = 0; i < n; i++) {
    const ca = A[i].codePointAt(0);
    const cb = B[i].codePointAt(0);
    if (ca < cb) return -1;
    if (ca > cb) return 1;
  }
  if (A.length < B.length) return -1;
  if (A.length > B.length) return 1;
  return 0;
}

function compareValues(a, b) {
  if (isNum(a) && isNum(b)) {
    const x = toNumeric(a);
    const y = toNumeric(b);
    if (typeof x === "number" && Number.isNaN(x)) return 0;
    if (typeof y === "number" && Number.isNaN(y)) return 0;
    if (x < y) return -1;
    if (x > y) return 1;
    return 0;
  }
  if (typeof a === "string" && typeof b === "string") {
    return codePointCompare(a, b);
  }
  const ta = a === null ? "NoneType" : typeof a;
  const tb = b === null ? "NoneType" : typeof b;
  const err = new TypeError(
    "'<' not supported between instances of '" + ta + "' and '" + tb + "'"
  );
  throw err;
}

export function median(values) {
  let items;
  if (values === null || values === undefined) {
    items = [];
  } else if (Array.isArray(values)) {
    items = values;
  } else if (typeof values === "string") {
    items = Array.from(values);
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values.length === "number") {
    items = Array.prototype.slice.call(values);
  } else {
    items = [];
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const ordered = items.slice().sort(compareValues);
  const mid = Math.floor(ordered.length / 2);

  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  const a = ordered[mid - 1];
  const b = ordered[mid];

  if (!isNum(a) || !isNum(b)) {
    if (typeof a === "string" && typeof b === "string") {
      throw new TypeError(
        "unsupported operand type(s) for /: 'str' and 'int'"
      );
    }
    throw new TypeError("unsupported operand type(s) for +");
  }

  const x = toNumeric(a);
  const y = toNumeric(b);

  if (typeof x === "bigint" && typeof y === "bigint") {
    const s = x + y;
    if (s % 2n === 0n) {
      const half = s / 2n;
      const asNum = Number(half);
      if (Number.isSafeInteger(asNum)) return asNum;
      return Number(s) / 2;
    }
    return Number(s) / 2;
  }

  const xn = typeof x === "bigint" ? Number(x) : x;
  const yn = typeof y === "bigint" ? Number(y) : y;
  return (xn + yn) / 2;
}