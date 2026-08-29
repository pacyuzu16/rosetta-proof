// Exact-integer aware port of the Python `invoice_total`.
//
// Python integers are arbitrary precision, so the subtotal/total must be
// computed with BigInt whenever the inputs are integral.  Only the
// `subtotal * tax_rate` product goes through IEEE-754 doubles, exactly as
// CPython does when multiplying an int by a float.

const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER);
const MIN_SAFE = -MAX_SAFE;

function isIntegral(v) {
  return typeof v === "bigint" || (typeof v === "number" && Number.isInteger(v));
}

function toBig(v) {
  return typeof v === "bigint" ? v : BigInt(v);
}

// Python's round() on a float: round-half-to-even, exact integer result.
function pyRoundToBigInt(x) {
  if (typeof x === "bigint") return x;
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
    // Already integral (covers every |x| >= 2**52); BigInt() is exact here.
    return BigInt(x);
  }
  const f = Math.floor(x);
  const d = x - f;
  let r;
  if (d < 0.5) {
    r = f;
  } else if (d > 0.5) {
    r = f + 1;
  } else {
    r = (Math.abs(f % 2) === 0) ? f : f + 1;
  }
  return BigInt(r);
}

// Round-half-to-even producing a JS number (float fallback path).
function pyRoundToNumber(x) {
  const b = pyRoundToBigInt(x);
  return Number(b);
}

function normalize(b) {
  if (typeof b !== "bigint") return b;
  if (b <= MAX_SAFE && b >= MIN_SAFE) return Number(b);
  return b;
}

export function invoice_total(unit_cents, qty, tax_rate) {
  const n1 = unit_cents.length;
  const n2 = qty.length;
  if (n1 !== n2) {
    throw new Error("unit_cents and qty must be the same length");
  }

  const n = n1;

  let allIntegral = true;
  for (let i = 0; i < n; i++) {
    if (!isIntegral(unit_cents[i]) || !isIntegral(qty[i])) {
      allIntegral = false;
      break;
    }
  }

  if (allIntegral) {
    let subtotal = 0n;
    for (let i = 0; i < n; i++) {
      const price = toBig(unit_cents[i]);
      const count = toBig(qty[i]);
      if (count < 0n) {
        throw new Error("quantity cannot be negative");
      }
      subtotal += price * count;
    }

    let tax;
    if (typeof tax_rate === "bigint") {
      tax = subtotal * tax_rate;
    } else {
      // int * float in Python: the int is converted to a double first.
      tax = pyRoundToBigInt(Number(subtotal) * tax_rate);
    }

    const total = subtotal + tax;
    return {
      subtotal_cents: normalize(subtotal),
      tax_cents: normalize(tax),
      total_cents: normalize(total),
    };
  }

  // Float path: at least one non-integral value, so Python's arithmetic is
  // float arithmetic too.
  let subtotal = 0;
  for (let i = 0; i < n; i++) {
    const price = Number(unit_cents[i]);
    const count = Number(qty[i]);
    if (count < 0) {
      throw new Error("quantity cannot be negative");
    }
    subtotal += price * count;
  }
  const tax = pyRoundToNumber(subtotal * Number(tax_rate));
  return {
    subtotal_cents: subtotal,
    tax_cents: tax,
    total_cents: subtotal + tax,
  };
}