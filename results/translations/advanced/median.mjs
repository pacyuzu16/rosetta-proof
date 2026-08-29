function compareStrings(a, b) {
  const A = Array.from(a);
  const B = Array.from(b);
  const n = Math.min(A.length, B.length);
  for (let i = 0; i < n; i++) {
    const ca = A[i].codePointAt(0);
    const cb = B[i].codePointAt(0);
    if (ca !== cb) return ca < cb ? -1 : 1;
  }
  if (A.length === B.length) return 0;
  return A.length < B.length ? -1 : 1;
}

function numericValue(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

export function median(values) {
  if (values === null || values === undefined) {
    throw new Error("median of empty sequence");
  }

  let items;
  if (typeof values === "string") {
    items = Array.from(values);
  } else if (Array.isArray(values)) {
    items = values.slice();
  } else if (typeof values[Symbol.iterator] === "function") {
    items = Array.from(values);
  } else if (typeof values === "number" || typeof values === "boolean") {
    throw new TypeError("object is not iterable");
  } else {
    items = Array.from(values);
  }

  if (items.length === 0) {
    throw new Error("median of empty sequence");
  }

  const allNumeric = items.every(
    (v) => typeof v === "number" || typeof v === "boolean"
  );
  const allStrings = items.every((v) => typeof v === "string");

  let ordered;
  if (allNumeric) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const a = numericValue(x[0]);
        const b = numericValue(y[0]);
        if (a < b) return -1;
        if (a > b) return 1;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else if (allStrings) {
    ordered = items
      .map((v, i) => [v, i])
      .sort((x, y) => {
        const c = compareStrings(x[0], y[0]);
        if (c !== 0) return c;
        return x[1] - y[1];
      })
      .map((p) => p[0]);
  } else {
    throw new TypeError("'<' not supported between instances of these types");
  }

  const mid = Math.floor(ordered.length / 2);
  if (ordered.length % 2 === 1) {
    return ordered[mid];
  }

  if (!allNumeric) {
    throw new TypeError("unsupported operand type(s) for /");
  }

  return (numericValue(ordered[mid - 1]) + numericValue(ordered[mid])) / 2;
}