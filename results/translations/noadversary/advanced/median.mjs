/**
 * Median of a sequence.
 * Middle value; the mean of the middle two when the count is even.
 */
export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values === "string") {
    items = Array.from(values);
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else {
    throw new TypeError("object is not iterable");
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const kind = (v) => {
    const t = typeof v;
    if (t === "number" || t === "bigint") return "num";
    if (t === "string") return "str";
    return "other";
  };

  const cmp = (a, b) => {
    const ka = kind(a);
    const kb = kind(b);
    if (ka !== kb || ka === "other") {
      throw new TypeError(
        "'<' not supported between instances of these types"
      );
    }
    // Relational operators between Number and BigInt are mathematically exact.
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
  };

  const ordered = items.slice().sort(cmp);
  const n = ordered.length;
  const mid = Math.floor(n / 2);

  if (n % 2 === 1) {
    return ordered[mid];
  }

  const a = ordered[mid - 1];
  const b = ordered[mid];

  if (kind(a) !== "num" || kind(b) !== "num") {
    throw new TypeError("unsupported operand type(s) for /");
  }

  if (typeof a === "bigint" && typeof b === "bigint") {
    // Python: int + int -> int, then int / 2 -> float (correctly rounded).
    // Rounding the exact sum to a double and then halving is exact.
    return Number(a + b) / 2;
  }

  const na = typeof a === "bigint" ? Number(a) : a;
  const nb = typeof b === "bigint" ? Number(b) : b;
  return (na + nb) / 2;
}