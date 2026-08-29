export function group_lengths(words) {
  const groups = {};
  for (const w of words) {
    const len = [...w].length;
    if (!Object.prototype.hasOwnProperty.call(groups, len)) {
      groups[len] = [];
    }
    groups[len].push(w);
  }
  return groups;
}