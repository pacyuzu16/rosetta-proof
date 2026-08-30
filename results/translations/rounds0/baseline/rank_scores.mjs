export function rankScores(names, scores) {
  if (names.length !== scores.length) {
    throw new Error("names and scores must be the same length");
  }
  const order = names.map((_, i) => i).sort((a, b) => {
    if (scores[a] !== scores[b]) return scores[b] - scores[a];
    if (names[a] < names[b]) return -1;
    if (names[a] > names[b]) return 1;
    return 0;
  });

  const out = [];
  let prevScore = null;
  let prevRank = 0;
  let hasPrev = false;

  order.forEach((i, idx) => {
    const pos = idx + 1;
    let rank;
    if (hasPrev && scores[i] === prevScore) {
      rank = prevRank;
    } else {
      rank = pos;
      prevRank = rank;
      prevScore = scores[i];
      hasPrev = true;
    }
    out.push({ name: names[i], score: scores[i], rank });
  });

  return out;
}

export { rankScores as rank_scores };