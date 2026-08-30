function toBigInt(value, name) {
  if (typeof value === "bigint") return value;
  if (typeof value === "number") {
    if (!Number.isFinite(value)) {
      throw new TypeError(`${name} must be an integer`);
    }
    if (!Number.isInteger(value)) {
      throw new TypeError(`${name} must be an integer`);
    }
    return BigInt(value);
  }
  if (typeof value === "string") {
    const s = value.trim();
    if (!/^[+-]?\d+$/.test(s)) {
      throw new TypeError(`${name} must be an integer`);
    }
    return BigInt(s);
  }
  if (typeof value === "boolean") {
    return value ? 1n : 0n;
  }
  throw new TypeError(`${name} must be an integer`);
}

function floorDiv(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  const p = toBigInt(periods, "periods");
  const r = toBigInt(rate_bp, "rate_bp");

  if (p < 0n) {
    throw new Error("periods cannot be negative");
  }
  if (r < 0n) {
    throw new Error("rate cannot be negative");
  }
  if (p > 1000n) {
    throw new Error("periods too large");
  }

  let amount = toBigInt(principal_cents, "principal_cents");

  for (let i = 0n; i < p; i++) {
    amount = amount + floorDiv(amount * r, 10000n);
  }
  return amount;
}