export function histogram(values, n_buckets) {
  if (typeof n_buckets === "boolean") n_buckets = n_buckets ? 1 : 0;
  if (typeof n_buckets !== "number" || Number.isNaN(n_buckets)) {
    if (typeof n_buckets === "bigint") {
      n_buckets = Number(n_buckets);
    } else {
      throw new TypeError("n_buckets must be a number");
    }
  }
  if (n_buckets <= 0) {
    throw new Error("n_buckets must be positive");
  }
  if (n_buckets > 10000) {
    throw new Error("n_buckets too large");
  }
  if (!Number.isInteger(n_buckets)) {
    throw new TypeError("can't multiply sequence by non-int of type 'float'");
  }

  const isEmpty =
    values === null ||
    values === undefined ||
    (typeof values.length === "number" ? values.length === 0 : false);

  if (isEmpty) {
    return new Array(n_buckets).fill(0);
  }

  const arr = Array.from(values);
  if (arr.length === 0) {
    return new Array(n_buckets).fill(0);
  }

  const nums = arr.map((v) => {
    if (typeof v === "boolean") return v ? 1 : 0;
    if (typeof v === "bigint") return Number(v);
    if (typeof v !== "number") {
      throw new TypeError("values must be numbers");
    }
    return v;
  });

  // Python's min/max: first element wins ties, NaN propagates positionally.
  let lo = nums[0];
  let hi = nums[0];
  for (let i = 1; i < nums.length; i++) {
    const v = nums[i];
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }

  const counts = new Array(n_buckets).fill(0);

  if (lo === hi) {
    counts[0] = nums.length;
    return counts;
  }

  const width = (hi - lo) / n_buckets;
  for (const v of nums) {
    let idx = Math.trunc((v - lo) / width);
    if (!Number.isFinite(idx)) {
      if (Number.isNaN(idx)) {
        throw new Error("cannot convert float NaN to integer");
      }
      throw new Error("cannot convert float infinity to integer");
    }
    if (idx >= n_buckets) {
      idx = n_buckets - 1;
    }
    counts[idx] += 1;
  }
  return counts;
}