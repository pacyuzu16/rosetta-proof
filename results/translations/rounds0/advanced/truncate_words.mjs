const PY_SPACE = new Set([
  "\t", "\n", "\v", "\f", "\r", " ",
  "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\xa0",
  "\u1680",
  "\u2000", "\u2001", "\u2002", "\u2003", "\u2004", "\u2005",
  "\u2006", "\u2007", "\u2008", "\u2009", "\u200a",
  "\u2028", "\u2029", "\u202f", "\u205f", "\u3000",
]);

function pyRstrip(chars) {
  let end = chars.length;
  while (end > 0 && PY_SPACE.has(chars[end - 1])) end--;
  return chars.slice(0, end);
}

export function truncate_words(text, max_chars) {
  let n;
  if (typeof max_chars === "boolean") {
    n = max_chars ? 1 : 0;
  } else if (typeof max_chars === "bigint") {
    n = max_chars;
  } else if (typeof max_chars === "number") {
    n = max_chars;
  } else {
    throw new TypeError("'<=' not supported between instances of given types");
  }

  if (n <= 0) return "";

  if (typeof text !== "string") {
    throw new TypeError("object of type has no len()");
  }

  const chars = Array.from(text);
  const len = chars.length;

  if (len <= n) return text;

  if (typeof n === "number" && !Number.isInteger(n)) {
    throw new TypeError("slice indices must be integers or None");
  }

  const limit = Number(n);
  let cut = chars.slice(0, limit);

  let lastSpace = -1;
  for (let i = cut.length - 1; i >= 0; i--) {
    if (cut[i] === " ") { lastSpace = i; break; }
  }
  if (lastSpace !== -1) {
    cut = cut.slice(0, lastSpace);
  }

  return pyRstrip(cut).join("") + "\u2026";
}