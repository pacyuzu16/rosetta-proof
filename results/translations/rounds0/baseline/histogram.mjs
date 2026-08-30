export function histogram(values, nBuckets) {
  // Count values into n equal-width buckets spanning min..max.
  if (nBuckets <= 0) {
    throw new Error("n_buckets must be positive");
  }
  if (nBuckets > 10000) {
    throw new Error("n_buckets too large");
  }
  if (!values || values.length === 0) {
    return new Array(nBuckets).fill(0);
  }
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const counts = new Array(nBuckets).fill(0);
  if (lo === hi) {
    counts[0] = values.length;
    return counts;
  }
  const width = (hi - lo) / nBuckets;
  for (const v of values) {
    let idx = Math.trunc((v - lo) / width);
    if (idx >= nBuckets) {
      idx = nBuckets - 1;
    }
    counts[idx] += 1;
  }
  return counts;
}