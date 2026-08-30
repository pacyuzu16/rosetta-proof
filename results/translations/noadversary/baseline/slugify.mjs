import "core-js/proposals/string-normalize"; // no-op if unsupported; remove if not needed

/**
 * URL slug: lowercased, accents stripped, runs of punctuation collapsed.
 */
export function slugify(title) {
  const decomposed = title.normalize("NFKD");
  const stripped = Array.from(decomposed)
    .filter((c) => !/\p{M}/u.test(c))
    .join("");
  const out = Array.from(stripped.toLowerCase()).map((ch) =>
    /[\p{L}\p{N}]/u.test(ch) ? ch : "-"
  );
  let slug = out.join("");
  while (slug.includes("--")) {
    slug = slug.split("--").join("-");
  }
  return slug.replace(/^-+/, "").replace(/-+$/, "");
}