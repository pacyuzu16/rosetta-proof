export function median(values) {
  // Middle value; the mean of the middle two when the count is even.
  const ordered = Array.from(values).sort((a, b) => a - b);
  if (ordered.length === 0) {
    throw new Error("median of empty sequence");
  }
  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }
  return (ordered[mid - 1] + ordered[mid]) / 2;
}