const WS = /[\t\n\v\f\r\x1c\x1d\x1e\x1f \x85\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000]+/;

export function normalize_ws(text) {
  if (typeof text !== "string") {
    throw new TypeError(
      "normalize_ws() argument must be a string, not " +
        (text === null ? "NoneType" : typeof text)
    );
  }
  const parts = text.split(WS).filter((s) => s.length > 0);
  return parts.join(" ");
}