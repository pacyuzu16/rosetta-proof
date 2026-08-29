export function parse_csv_row(line) {
    const chars = Array.from(line);
    const fields = [];
    let cur = [];
    let in_quotes = false;
    let i = 0;
    const n = chars.length;
    while (i < n) {
        const ch = chars[i];
        if (in_quotes) {
            if (ch === '"') {
                if (i + 1 < n && chars[i + 1] === '"') {
                    cur.push('"');
                    i += 2;
                    continue;
                }
                in_quotes = false;
            } else {
                cur.push(ch);
            }
        } else if (ch === '"') {
            in_quotes = true;
        } else if (ch === ",") {
            fields.push(cur.join(""));
            cur = [];
        } else {
            cur.push(ch);
        }
        i += 1;
    }
    if (in_quotes) {
        throw new Error("unterminated quoted field");
    }
    fields.push(cur.join(""));
    return fields;
}