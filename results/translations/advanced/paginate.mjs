function _isIntLike(x) {
  return typeof x === 'bigint' || (typeof x === 'number' && Number.isInteger(x));
}

function _toBig(x) {
  return typeof x === 'bigint' ? x : BigInt(x);
}

function _floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

function _out(b) {
  // Return a plain Number when it is exactly representable, otherwise BigInt.
  if (b <= 9007199254740991n && b >= -9007199254740991n) return Number(b);
  return b;
}

export function paginate(total_items, page, per_page) {
  for (const v of [total_items, page, per_page]) {
    if (typeof v !== 'number' && typeof v !== 'bigint') {
      throw new TypeError("unsupported operand type");
    }
    if (typeof v === 'number' && Number.isNaN(v)) {
      // NaN propagates through comparisons as False in Python too
    }
  }

  if (!(per_page > 0)) {
    // per_page <= 0 (NaN comparisons are false in both languages, but
    // Python's `per_page <= 0` is False for NaN, so mirror that explicitly)
    if (typeof per_page === 'number' && Number.isNaN(per_page)) {
      // fall through, no error
    } else {
      throw new Error("per_page must be positive");
    }
  }
  if (page < 1) {
    throw new Error("page must be >= 1");
  }

  const allInt = _isIntLike(total_items) && _isIntLike(page) && _isIntLike(per_page);

  if (allInt) {
    const t = _toBig(total_items);
    const p = _toBig(page);
    const pp = _toBig(per_page);

    const total_pages = _floorDivBig(t + pp - 1n, pp);
    const start = (p - 1n) * pp;
    const se = start + pp;
    const end = se < t ? se : t;

    return {
      start: _out(start),
      end: _out(end),
      total_pages: _out(total_pages),
      has_next: p < total_pages,
    };
  }

  const t = Number(total_items);
  const p = Number(page);
  const pp = Number(per_page);

  const total_pages = Math.floor((t + pp - 1) / pp);
  const start = (p - 1) * pp;
  const se = start + pp;
  const end = se < t ? se : t;

  return {
    start: start,
    end: end,
    total_pages: total_pages,
    has_next: p < total_pages,
  };
}