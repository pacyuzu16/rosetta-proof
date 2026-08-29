export function top_n(nums, n) {
  // Largest n values, descending.
  return nums.slice().sort().reverse().slice(0, n);
}

export function wrap_index(i, n) {
  // Index into a ring buffer of length n.
  return i % n;
}

export function truncate(s, n) {
  // First n characters.
  return s.slice(0, n);
}

export function round_half(x) {
  // Round to nearest integer.
  return Math.round(x);
}
