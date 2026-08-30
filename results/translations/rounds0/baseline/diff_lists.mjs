export function diff_lists(a, b) {
    const sa = new Set(a);
    const sb = new Set(b);
    const only_a = [...sa].filter((x) => !sb.has(x));
    const only_b = [...sb].filter((x) => !sa.has(x));
    const both = [...sa].filter((x) => sb.has(x));
    const cmp = (x, y) => (x < y ? -1 : x > y ? 1 : 0);
    return {
        only_a: only_a.sort(cmp),
        only_b: only_b.sort(cmp),
        both: both.sort(cmp),
    };
}