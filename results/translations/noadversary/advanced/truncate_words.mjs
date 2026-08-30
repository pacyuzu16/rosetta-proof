const PY_WS = "\t\n\v\f\r \u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000";

function rstripPy(s) {
  let i = s.length;
  while (i > 0 && PY_WS.indexOf(s[i - 1]) !== -1) i--;
  return s.slice(0, i);
}

export function truncate_words(text, max_chars) {
  if (max_chars <= 0) return "";
  const chars = Array.from(text);
  const len = chars.length;
  if (len <= max_chars) return text;
  // max_chars < len here, so it is safely representable as a Number
  const n = Number(max_chars);
  let cut = chars.slice(0, n);
  const idx = cut.lastIndexOf(" ");
  if (idx !== -1) {
    cut = cut.slice(0, idx);
  }
  return rstripPy(cut.join("")) + "\u2026";
}