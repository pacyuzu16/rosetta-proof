export function truncateWords(text, maxChars) {
  /**
   * Trim to maxChars without splitting a word, adding an ellipsis if cut.
   */
  if (maxChars <= 0) {
    return "";
  }
  if (text.length <= maxChars) {
    return text;
  }
  let cut = text.slice(0, maxChars);
  if (cut.includes(" ")) {
    cut = cut.slice(0, cut.lastIndexOf(" "));
  }
  return cut.trimEnd() + "…";
}