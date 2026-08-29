const PY_WS = "\\t\\n\\x0b\\f\\r\\x1c\\x1d\\x1e\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const _wsRun = new RegExp("[" + PY_WS + "]+", "g");
const _wsEdge = new RegExp("^[" + PY_WS + "]+|[" + PY_WS + "]+$", "g");

export function normalize_ws(text) {
  return text.replace(_wsEdge, "").replace(_wsRun, " ");
}