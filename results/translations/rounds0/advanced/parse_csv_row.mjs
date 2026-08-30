export function parse_csv_row(line) {
  if (typeof line !== "string") {
    throw new TypeError("parse_csv_row() expects a string");
  }
  const fields = [];
  let cur = [];
  let inQuotes = false;
  let i = 0;
  const n = line.length;
  while (i < n) {
    const ch = line[i];
    if (inQuotes) {
      if (ch === '"') {
        if (i + 1 < n && line[i + 1] === '"') {
          cur.push('"');
          i += 2;
          continue;
        }
        inQuotes = false;
      } else {
        cur.push(ch);
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ",") {
      fields.push(cur.join(""));
      cur = [];
    } else {
      cur.push(ch);
    }
    i += 1;
  }
  if (inQuotes) {
    throw new Error("unterminated quoted field");
  }
  fields.push(cur.join(""));
  return fields;
}