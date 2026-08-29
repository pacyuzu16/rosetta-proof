function cmpStr(a, b) {
  const A = Array.from(String(a));
  const B = Array.from(String(b));
  const n = Math.min(A.length, B.length);
  for (let k = 0; k < n; k++) {
    const ca = A[k].codePointAt(0);
    const cb = B[k].codePointAt(0);
    if (ca !== cb) return ca < cb ? -1 : 1;
  }
  if (A.length !== B.length) return A.length < B.length ? -1 : 1;
  return 0;
}

export function rank_scores(names, scores) {
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const order = Array.from({ length: names.length }, (_, i) => i);
  order.sort((a, b) => {
    if (scores[a] !== scores[b]) {
      return scores[a] > scores[b] ? -1 : 1;
    }
    return cmpStr(names[a], names[b]);
  });
  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let pos = 0;
  for (const i of order) {
    pos += 1;
    let rank;
    if (scores[i] === prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = scores[i];
    }
    out.push({ name: names[i], score: scores[i], rank: rank });
  }
  return out;
}