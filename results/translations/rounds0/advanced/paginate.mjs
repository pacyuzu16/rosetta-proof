function isIntLike(x) {
  return typeof x === 'bigint' || (typeof x === 'number' && Number.isInteger(x));
}

function toBig(x) {
  return typeof x === 'bigint' ? x : BigInt(x);
}

function floorDivBig(a, b) {
  let q = a / b;
  if ((a % b !== 0n) && ((a < 0n) !== (b < 0n))) q -= 1n;
  return q;
}

function shrink(x) {
  // Return a Number when exactly representable, otherwise keep BigInt
  if (x <= 9007199254740991n && x >= -9007199254740991n) return Number(x);
  return x;
}

export function paginate(total_items, page, per_page) {
  const exact = isIntLike(total_items) && isIntLike(page) && isIntLike(per_page);

  if (exact) {
    const T = toBig(total_items);
    const P = toBig(page);
    const N = toBig(per_page);

    if (N <= 0n) throw new Error("per_page must be positive");
    if (P < 1n) throw new Error("page must be >= 1");

    const total_pages = floorDivBig(T + N - 1n, N);
    const start = (P - 1n) * N;
    const endCand = start + N;
    const end = endCand < T ? endCand : T;

    return {
      start: shrink(start),
      end: shrink(end),
      total_pages: shrink(total_pages),
      has_next: P < total_pages
    };
  }

  const T = Number(total_items);
  const P = Number(page);
  const N = Number(per_page);

  if (N <= 0) throw new Error("per_page must be positive");
  if (P < 1) throw new Error("page must be >= 1");

  const total_pages = Math.floor((T + N - 1) / N);
  const start = (P - 1) * N;
  const endCand = start + N;
  let end;
  if (Number.isNaN(endCand) || Number.isNaN(T)) {
    end = endCand;
  } else {
    end = endCand <= T ? endCand : T;
  }

  return {
    start: start,
    end: end,
    total_pages: total_pages,
    has_next: P < total_pages
  };
}