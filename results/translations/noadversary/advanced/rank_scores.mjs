const NO_PREV = Symbol("no_prev");

function codePoints(s) {
  const out = [];
  for (const ch of s) out.push(ch.codePointAt(0));
  return out;
}

function compareNames(a, b) {
  const ta = typeof a, tb = typeof b;
  const aNum = ta === "number" || ta === "boolean" || ta === "bigint";
  const bNum = tb === "number" || tb === "boolean" || tb === "bigint";
  if (ta === "string" && tb === "string") {
    const ca = codePoints(a), cb = codePoints(b);
    const n = Math.min(ca.length, cb.length);
    for (let i = 0; i < n; i++) {
      if (ca[i] < cb[i]) return -1;
      if (ca[i] > cb[i]) return 1;
    }
    if (ca.length < cb.length) return -1;
    if (ca.length > cb.length) return 1;
    return 0;
  }
  if (aNum && bNum) {
    if (a < b) return -1;
    if (b < a) return 1;
    return 0;
  }
  throw new TypeError(
    `'<' not supported between instances of '${ta}' and '${tb}'`
  );
}

function negate(x) {
  const t = typeof x;
  if (t === "bigint") return -x;
  if (t === "number") return -x;
  if (t === "boolean") return -(x ? 1 : 0);
  throw new TypeError(`bad operand type for unary -: '${t}'`);
}

function compareNeg(a, b) {
  if (a < b) return -1;
  if (b < a) return 1;
  return 0;
}

export function rank_scores(names, scores) {
  if (names == null || scores == null || names.length === undefined || scores.length === undefined) {
    throw new TypeError("object of this type has no len()");
  }
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const n = names.length;
  const negs = new Array(n);
  for (let i = 0; i < n; i++) negs[i] = negate(scores[i]);

  const order = Array.from({ length: n }, (_, i) => i);
  order.sort((i, j) => {
    const c = compareNeg(negs[i], negs[j]);
    if (c !== 0) return c;
    const d = compareNames(names[i], names[j]);
    if (d !== 0) return d;
    return 0;
  });

  const out = [];
  let prevScore = NO_PREV;
  let prevRank = 0;
  for (let pos = 1; pos <= n; pos++) {
    const i = order[pos - 1];
    const s = scores[i];
    let rank;
    if (prevScore !== NO_PREV && s == prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = s;
    }
    out.push({ name: names[i], score: s, rank: rank });
  }
  return out;
}