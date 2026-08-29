function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) {
    q -= 1n;
  }
  return q;
}

function makeError(name, message) {
  const e = new Error(message);
  e.name = name;
  return e;
}

function valueError(message) {
  return makeError("ValueError", message);
}

function typeError(message) {
  return makeError("TypeError", message);
}

function isIntLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isInteger(x);
  if (typeof x === "string") return /^[+-]?\d+$/.test(x.trim());
  return false;
}

function isNumericLike(x) {
  if (typeof x === "bigint") return true;
  if (typeof x === "boolean") return true;
  if (typeof x === "number") return Number.isFinite(x) || Number.isNaN(x) || !Number.isFinite(x);
  return false;
}

function toBig(x) {
  if (typeof x === "bigint") return x;
  if (typeof x === "boolean") return x ? 1n : 0n;
  if (typeof x === "string") return BigInt(x.trim());
  // number known to be an integer
  return BigInt(x);
}

function toNum(x) {
  if (typeof x === "bigint") return Number(x);
  if (typeof x === "boolean") return x ? 1 : 0;
  if (typeof x === "string") return Number(x.trim());
  return x;
}

export function compound_interest(principal_cents, rate_bp, periods) {
  // Python would raise TypeError when comparing / iterating non-numeric or
  // non-integer values; mirror that here.
  if (!isNumericLike(periods) && typeof periods !== "number") {
    throw typeError("'" + typeof periods + "' object cannot be compared");
  }
  if (typeof periods === "number" && Number.isNaN(periods)) {
    // NaN comparisons are all false in both languages; range() then fails.
    throw typeError("'float' object cannot be interpreted as an integer");
  }
  if (!isNumericLike(rate_bp)) {
    throw typeError("unsupported operand type for comparison");
  }

  const periodsNum = typeof periods === "bigint" ? Number(periods) : toNum(periods);
  const rateNum = toNum(rate_bp);

  if (periodsNum < 0) {
    throw valueError("periods cannot be negative");
  }
  if (rateNum < 0) {
    throw valueError("rate cannot be negative");
  }
  if (periodsNum > 1000) {
    throw valueError("periods too large");
  }

  // range() requires an integer.
  if (!isIntLike(periods) || typeof periods === "string") {
    throw typeError("'float' object cannot be interpreted as an integer");
  }

  const n = periodsNum;

  // If both principal and rate are integral, use exact BigInt arithmetic to
  // avoid floating-point precision loss. Otherwise mirror Python's float
  // floor-division semantics.
  if (isIntLike(principal_cents) && isIntLike(rate_bp)) {
    let amount = toBig(principal_cents);
    const rate = toBig(rate_bp);
    for (let i = 0; i < n; i++) {
      amount = amount + floorDivBig(amount * rate, 10000n);
    }
    return amount;
  }

  let amount = toNum(principal_cents);
  const rate = rateNum;
  for (let i = 0; i < n; i++) {
    amount = amount + Math.floor((amount * rate) / 10000);
  }
  return amount;
}