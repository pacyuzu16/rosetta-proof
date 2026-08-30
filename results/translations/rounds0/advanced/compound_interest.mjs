function isIntLike(v) {
  if (typeof v === "bigint") return true;
  if (typeof v === "number") return Number.isFinite(v) && Number.isInteger(v);
  if (typeof v === "string") return /^[+-]?\d+$/.test(v.trim());
  return false;
}

function toBig(v) {
  if (typeof v === "bigint") return v;
  if (typeof v === "number") {
    if (!Number.isFinite(v) || !Number.isInteger(v)) {
      throw new TypeError("expected an integer");
    }
    return BigInt(v);
  }
  if (typeof v === "string") {
    const s = v.trim();
    if (!/^[+-]?\d+$/.test(s)) throw new TypeError("expected an integer");
    return BigInt(s);
  }
  if (typeof v === "boolean") return v ? 1n : 0n;
  throw new TypeError("expected an integer");
}

function toNum(v) {
  if (typeof v === "bigint") return Number(v);
  if (typeof v === "number") return v;
  if (typeof v === "boolean") return v ? 1 : 0;
  if (typeof v === "string") {
    const s = v.trim();
    if (!/^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/.test(s)) {
      throw new TypeError("expected a number");
    }
    return Number(s);
  }
  throw new TypeError("expected a number");
}

function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  // ordering-safe comparisons (exact for integers, float-aware otherwise)
  const periodsNum = toNum(periods);
  if (Number.isNaN(periodsNum)) throw new TypeError("invalid comparison");
  if (periodsNum < 0) throw new Error("ValueError: periods cannot be negative");

  const rateNum = toNum(rate_bp);
  if (Number.isNaN(rateNum)) throw new TypeError("invalid comparison");
  if (rateNum < 0) throw new Error("ValueError: rate cannot be negative");

  if (periodsNum > 1000) throw new Error("ValueError: periods too large");

  if (!isIntLike(periods)) {
    throw new TypeError("'float' object cannot be interpreted as an integer");
  }
  const n = Number(toBig(periods));

  const exact = isIntLike(principal_cents) && isIntLike(rate_bp);

  if (exact) {
    let amount = toBig(principal_cents);
    const rate = toBig(rate_bp);
    const TEN_K = 10000n;
    for (let i = 0; i < n; i++) {
      amount = amount + floorDivBig(amount * rate, TEN_K);
    }
    return amount;
  }

  let amount = toNum(principal_cents);
  const rate = toNum(rate_bp);
  for (let i = 0; i < n; i++) {
    amount = amount + Math.floor((amount * rate) / 10000);
  }
  return amount;
}