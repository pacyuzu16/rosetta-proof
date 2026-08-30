const WS_CLASS = "\\t\\n\\v\\f\\r \\u001c\\u001d\\u001e\\u001f\\u0085\\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const WS_SPLIT = new RegExp("[" + WS_CLASS + "]+", "g");
const WS_TRIM = new RegExp("^[" + WS_CLASS + "]+|[" + WS_CLASS + "]+$", "g");

export function normalize_ws(text) {
  if (typeof text !== "string") {
    throw new TypeError("normalize_ws() expects a string");
  }
  const trimmed = text.replace(WS_TRIM, "");
  if (trimmed === "") return "";
  return trimmed.replace(WS_SPLIT, " ");
}