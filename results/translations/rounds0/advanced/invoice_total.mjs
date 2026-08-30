function pyRoundHalfEven(x) {
  if (typeof x !== "number") {
    throw new TypeError("expected a number");
  }
  if (Number.isNaN(x)) {
    throw new Error("ValueError: cannot convert float NaN to integer");
  }
  if (!Number.isFinite(x)) {
    throw new Error("OverflowError: cannot convert float infinity to integer");
  }
  if (Number.isInteger(x)) {
    return x === 0 ? 0 : x;
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (f % 2 === 0) ? f : f + 1;
  }
  return r === 0 ? 0 : r;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }
  let subtotal = 0;
  const n = Math.min(n1, n2);
  for (let i = 0; i < n; i++) {
    const price = unit_cents[i];
    const count = qty[i];
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundHalfEven(subtotal * tax_rate);
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}