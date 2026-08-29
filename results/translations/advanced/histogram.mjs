function isNumericScalar(x) {
  return (
    typeof x === "number" ||
    typeof x === "bigint" ||
    typeof x === "boolean"
  );
}

function toNum(x) {
  if (typeof x === "bigint") return Number(x);
  if (typeof x === "boolean") return x ? 1 : 0;
  return x;
}

function toBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x === "boolean") return x ? 1n : 0n;
  if (typeof x === "number" && Number.isInteger(x)) return BigInt(x);
  return null;
}

// Exact difference when both operands are integral (mirrors Python int math),
// otherwise plain float subtraction.
function sub(a, b) {
  const ba = toBig(a);
  const bb = toBig(b);
  if (ba !== null && bb !== null) {
    return Number(ba - bb);
  }
  return toNum(a) - toNum(b);
}

function eq(a, b) {
  const ba = toBig(a);
  const bb = toBig(b);
  if (ba !== null && bb !== null) {
    return ba === bb;
  }
  if (a === null && b === null) return true;
  if (a === undefined && b === undefined) return true;
  if (a === null || b === null || a === undefined || b === undefined) {
    return a === b;
  }
  if (typeof a === "string" && typeof b === "string") return a === b;
  // NaN-aware: NaN != NaN, matching Python float semantics
  return toNum(a) === toNum(b);
}

function typeName(x) {
  if (x === null || x === undefined) return "NoneType";
  if (typeof x === "boolean") return "bool";
  if (typeof x === "bigint") return "int";
  if (typeof x === "number") return Number.isInteger(x) ? "int" : "float";
  if (typeof x === "string") return "str";
  if (Array.isArray(x)) return "list";
  return typeof x;
}

// Python-style ordering comparison: raises TypeError for incomparable operands.
function lessThan(a, b) {
  if (isNumericScalar(a) && isNumericScalar(b)) {
    if (typeof a === "bigint" || typeof b === "bigint") {
      const ba = typeof a === "boolean" ? (a ? 1n : 0n) : a;
      const bb = typeof b === "boolean" ? (b ? 1n : 0n) : b;
      return ba < bb;
    }
    return toNum(a) < toNum(b);
  }
  if (typeof a === "string" && typeof b === "string") {
    return a < b;
  }
  throw new TypeError(
    "'<' not supported between instances of '" +
      typeName(a) +
      "' and '" +
      typeName(b) +
      "'"
  );
}

export function histogram(values, n_buckets) {
  if (n_buckets <= 0) {
    throw new Error("n_buckets must be positive");
  }
  if (n_buckets > 10000) {
    throw new Error("n_buckets too large");
  }
  if (!values || values.length === 0) {
    return new Array(Number(n_buckets)).fill(0);
  }

  const n = Number(n_buckets);

  // Replicate Python's min()/max(): first element is the initial candidate,
  // update only on a strict comparison (so NaN propagates the same way, and
  // incomparable elements raise TypeError just like Python).
  let lo = values[0];
  let hi = values[0];
  for (let i = 1; i < values.length; i++) {
    const v = values[i];
    if (lessThan(v, lo)) lo = v;
    if (lessThan(hi, v)) hi = v;
  }

  const counts = new Array(n).fill(0);
  if (eq(lo, hi)) {
    counts[0] = values.length;
    return counts;
  }

  const width = sub(hi, lo) / n;
  for (const v of values) {
    const raw = sub(v, lo) / width;
    if (Number.isNaN(raw)) {
      throw new Error("cannot convert float NaN to integer");
    }
    if (!Number.isFinite(raw)) {
      throw new Error("cannot convert float infinity to integer");
    }
    let idx = Math.trunc(raw);
    if (idx >= n) {
      idx = n - 1;
    }
    counts[idx] += 1;
  }
  return counts;
}