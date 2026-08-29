def truncate_words(text, max_chars):
    """Trim to max_chars without splitting a word, adding an ellipsis if cut."""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip() + "…"
