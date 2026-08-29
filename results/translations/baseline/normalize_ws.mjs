export function normalizeWs(text) {
  // Collapse every run of whitespace to a single space and trim the ends.
  const trimmed = text.trim();
  return trimmed === "" ? "" : trimmed.split(/\s+/).join(" ");
}

export { normalizeWs as normalize_ws };