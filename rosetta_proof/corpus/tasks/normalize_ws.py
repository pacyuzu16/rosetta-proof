def normalize_ws(text):
    """Collapse every run of whitespace to a single space and trim the ends."""
    return " ".join(text.split())
