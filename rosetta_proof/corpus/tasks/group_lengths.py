def group_lengths(words):
    """Map word length -> the words of that length, in first-seen order."""
    groups = {}
    for w in words:
        groups.setdefault(len(w), []).append(w)
    return groups
