function isNumLike(v) {
  return typeof v === "number" || typeof v === "bigint" || typeof v === "boolean";
}

function toComparableNum(v) {
  if (typeof v === "boolean") return v ? 1 : 0;
  return v;
}

function cmpNum(a, b) {
  const x = toComparableNum(a);
  const y = toComparableNum(b);
  if (x < y) return -1;
  if (x > y) return 1;
  if (x == y) return 0; // eslint-disable-line eqeqeq
  return 0; // NaN involved; treat as incomparable/equal
}

function cmpStr(a, b) {
  if (a === b) return 0;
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

function cmpName(a, b) {
  if (typeof a === "string" && typeof b === "string") return cmpStr(a, b);
  if (isNumLike(a) && isNumLike(b)) return cmpNum(a, b);
  throw new TypeError(
    "'<' not supported between instances of '" +
      (typeof a) +
      "' and '" +
      (typeof b) +
      "'"
  );
}

function scoresEqual(a, b) {
  if (a === null || a === undefined || b === null || b === undefined) {
    return (a === null || a === undefined) && (b === null || b === undefined);
  }
  const x = toComparableNum(a);
  const y = toComparableNum(b);
  if (typeof x === "number" && Number.isNaN(x)) return false;
  if (typeof y === "number" && Number.isNaN(y)) return false;
  return x == y; // eslint-disable-line eqeqeq
}

export function rank_scores(names, scores) {
  const n = names.length;
  const m = scores.length;
  if (n !== m) {
    throw new Error("names and scores must be the same length");
  }

  for (let i = 0; i < n; i++) {
    if (!isNumLike(scores[i])) {
      throw new TypeError(
        "bad operand type for unary -: '" + typeof scores[i] + "'"
      );
    }
  }

  const order = [];
  for (let i = 0; i < n; i++) order.push(i);

  order.sort((i, j) => {
    // key is (-score, name); descending on score
    const c = cmpNum(scores[j], scores[i]);
    if (c !== 0) return c;
    const d = cmpName(names[i], names[j]);
    if (d !== 0) return d;
    return i - j;
  });

  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let havePrev = false;

  for (let pos = 1; pos <= order.length; pos++) {
    const i = order[pos - 1];
    let rank;
    if (havePrev && scoresEqual(scores[i], prevScore)) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = scores[i];
      havePrev = true;
    }
    out.push({ name: names[i], score: scores[i], rank: rank });
  }

  return out;
}