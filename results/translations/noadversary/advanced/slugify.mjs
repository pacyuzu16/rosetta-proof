// URL slug: lowercased, accents stripped, runs of punctuation collapsed.

const COMBINING_CACHE = new Map();

/**
 * Determines whether a code point has a non-zero canonical combining class,
 * mirroring Python's unicodedata.combining(c) != 0.
 *
 * The input characters come from an NFKD-normalized string, so each of them is
 * already fully decomposed (NFD-stable). We detect a non-zero combining class
 * by observing canonical reordering:
 *   - "\u0300" (ccc 230) followed by c reorders iff 1 <= ccc(c) < 230
 *   - c followed by "\u0334" (ccc 1) reorders iff ccc(c) > 1
 * A starter (ccc 0) never participates in reordering, so neither probe changes.
 */
function isCombining(ch) {
  const cached = COMBINING_CACHE.get(ch);
  if (cached !== undefined) return cached;

  const probe1 = "\u0300" + ch;
  const probe2 = ch + "\u0334";
  const result =
    probe1.normalize("NFD") !== probe1 || probe2.normalize("NFD") !== probe2;

  COMBINING_CACHE.set(ch, result);
  return result;
}

const ALNUM_RE = /^[\p{L}\p{N}]$/u;

function isAlnum(ch) {
  return ALNUM_RE.test(ch);
}

export function slugify(title) {
  if (typeof title !== "string") {
    throw new TypeError(
      "normalize() argument 2 must be str, not " +
        (title === null
          ? "NoneType"
          : Array.isArray(title)
          ? "list"
          : typeof title)
    );
  }

  const decomposed = title.normalize("NFKD");

  let stripped = "";
  for (const c of decomposed) {
    if (!isCombining(c)) stripped += c;
  }

  const lowered = stripped.toLowerCase();

  let out = "";
  for (const ch of lowered) {
    out += isAlnum(ch) ? ch : "-";
  }

  // Collapse runs of "-" (equivalent to repeatedly replacing "--" with "-").
  let slug = out.replace(/-+/g, "-");

  // Strip leading/trailing "-".
  slug = slug.replace(/^-+/, "").replace(/-+$/, "");

  return slug;
}