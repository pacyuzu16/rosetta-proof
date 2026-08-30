export function group_lengths(words) {
    const groups = {};
    for (const w of words) {
        if (!(w.length in groups)) {
            groups[w.length] = [];
        }
        groups[w.length].push(w);
    }
    return groups;
}