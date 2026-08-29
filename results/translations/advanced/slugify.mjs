function slugify(title) {
    const decomposed = title.normalize("NFKD");

    let stripped = "";
    for (const c of decomposed) {
        // unicodedata.combining(c) != 0  <->  combining mark
        if (!/\p{M}/u.test(c)) {
            stripped += c;
        }
    }

    const lowered = stripped.toLowerCase();

    let out = "";
    for (const ch of lowered) {
        // Python str.isalnum(): letters (\p{L}) or numeric (\p{N})
        if (/^[\p{L}\p{N}]+$/u.test(ch)) {
            out += ch;
        } else {
            out += "-";
        }
    }

    let slug = out;
    while (slug.includes("--")) {
        slug = slug.replace(/--/g, "-");
    }

    // strip leading/trailing "-"
    let start = 0;
    let end = slug.length;
    while (start < end && slug[start] === "-") start++;
    while (end > start && slug[end - 1] === "-") end--;
    return slug.slice(start, end);
}

export { slugify };