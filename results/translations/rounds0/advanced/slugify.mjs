// Port of the Python slugify module.

const _combCache = new Map();

function _isCombining(ch) {
  let cached = _combCache.get(ch);
  if (cached !== undefined) return cached;

  let result = false;
  try {
    const d = ch.normalize("NFD");
    // A character with canonical combining class > 1 will be reordered
    // before a following ccc==1 mark (U+0334).
    const a = d + "\u0334";
    if (a.normalize("NFD") !== a) {
      result = true;
    } else {
      // A character with 0 < ccc < 230 will be reordered after a preceding
      // ccc==230 mark (U+0301).
      const b = "\u0301" + d;
      if (b.normalize("NFD") !== b) result = true;
    }
  } catch (e) {
    result = false;
  }
  _combCache.set(ch, result);
  return result;
}

const _ALNUM_RE = /^[\p{L}\p{Nd}\p{Nl}\p{No}]$/u;

function _isAlnum(ch) {
  return _ALNUM_RE.test(ch);
}

export function slugify(title) {
  if (typeof title !== "string") {
    throw new TypeError(
      "normalize() argument 2 must be str, not " +
        (title === null ? "None" : typeof title)
    );
  }

  const decomposed = title.normalize("NFKD");

  let stripped = "";
  for (const c of decomposed) {
    if (!_isCombining(c)) stripped += c;
  }

  const lowered = stripped.toLowerCase();

  let out = "";
  for (const ch of lowered) {
    out += _isAlnum(ch) ? ch : "-";
  }

  let slug = out.replace(/-{2,}/gu, "-");

  // strip("-")
  let start = 0;
  let end = slug.length;
  while (start < end && slug[start] === "-") start++;
  while (end > start && slug[end - 1] === "-") end--;

  return slug.slice(start, end);
}