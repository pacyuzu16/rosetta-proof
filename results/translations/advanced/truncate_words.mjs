const PY_WS = "\t\n\r\x0b\x0c \x1c\x1d\x1e\x1f\x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000";

function rstrip(s) {
  const chars = Array.from(s);
  let end = chars.length;
  while (end > 0 && PY_WS.indexOf(chars[end - 1]) !== -1) {
    end--;
  }
  return chars.slice(0, end).join("");
}

export function truncate_words(text, max_chars) {
  if (max_chars <= 0) {
    return "";
  }
  const chars = Array.from(text);
  if (chars.length <= max_chars) {
    return text;
  }
  let cut = chars.slice(0, max_chars);
  let lastSpace = -1;
  for (let i = cut.length - 1; i >= 0; i--) {
    if (cut[i] === " ") {
      lastSpace = i;
      break;
    }
  }
  if (lastSpace !== -1) {
    cut = cut.slice(0, lastSpace);
  }
  return rstrip(cut.join("")) + "\u2026";
}