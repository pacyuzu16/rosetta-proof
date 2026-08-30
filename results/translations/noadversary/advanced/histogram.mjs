function isBig(x) { return typeof x === 'bigint'; }

function diffAsNumber(a, b) {
  if (isBig(a) && isBig(b)) return Number(a - b);
  return Number(a) - Number(b);
}

export function histogram(values, n_buckets) {
  // Python evaluates the comparisons first; NaN fails both and falls through.
  if (n_buckets <= 0) {
    throw new Error("ValueError: n_buckets must be positive");
  }
  if (n_buckets > 10000) {
    throw new Error("ValueError: n_buckets too large");
  }

  // [0] * n_buckets requires an integer in Python.
  let n;
  if (isBig(n_buckets)) {
    n = Number(n_buckets);
  } else if (typeof n_buckets === 'number' && Number.isInteger(n_buckets)) {
    n = n_buckets;
  } else if (typeof n_buckets === 'boolean') {
    n = n_buckets ? 1 : 0;
  } else {
    throw new TypeError(
      "can't multiply sequence by non-int of type '" + typeof n_buckets + "'"
    );
  }

  const counts = new Array(n).fill(0);

  if (values === null || values === undefined || values.length === 0) {
    return counts;
  }

  const len = values.length;

  // Mirror Python's min()/max(): keep the first element unless a strict
  // comparison succeeds, so NaN propagates exactly the way CPython does.
  let lo = values[0];
  let hi = values[0];
  for (let i = 1; i < len; i++) {
    const v = values[i];
    if (v < lo) lo = v;
    if (hi < v) hi = v;
  }

  // Python's `lo == hi`: NaN == NaN is False, and int/float cross-compare.
  // eslint-disable-next-line eqeqeq
  const equal = (lo == hi);
  if (equal) {
    counts[0] = len;
    return counts;
  }

  const width = diffAsNumber(hi, lo) / n;

  for (let i = 0; i < len; i++) {
    const v = values[i];
    const x = diffAsNumber(v, lo) / width;
    if (Number.isNaN(x)) {
      throw new Error("ValueError: cannot convert float NaN to integer");
    }
    if (!Number.isFinite(x)) {
      throw new Error("OverflowError: cannot convert float infinity to integer");
    }
    let idx = Math.trunc(x);
    if (idx >= n) {
      idx = n - 1;
    }
    counts[idx] += 1;
  }

  return counts;
}