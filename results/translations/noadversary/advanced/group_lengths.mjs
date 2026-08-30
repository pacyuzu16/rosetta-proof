export function group_lengths(words) {
  if (words === null || words === undefined || typeof words[Symbol.iterator] !== "function") {
    throw new TypeError("'" + typeof words + "' object is not iterable");
  }
  const groups = new Map();
  for (const w of words) {
    let n;
    if (typeof w === "string") {
      // Python len() counts Unicode code points, not UTF-16 code units
      let count = 0;
      for (const _ch of w) count++;
      n = count;
    } else if (Array.isArray(w)) {
      n = w.length;
    } else if (w instanceof Map || w instanceof Set) {
      n = w.size;
    } else if (w !== null && w !== undefined && typeof w.length === "number") {
      n = w.length;
    } else if (w !== null && typeof w === "object") {
      n = Object.keys(w).length;
    } else {
      throw new TypeError("object of type '" + (w === null ? "NoneType" : typeof w) + "' has no len()");
    }
    let bucket = groups.get(n);
    if (bucket === undefined) {
      bucket = [];
      groups.set(n, bucket);
    }
    bucket.push(w);
  }
  return groups;
}