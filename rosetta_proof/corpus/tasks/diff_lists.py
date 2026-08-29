def diff_lists(a, b):
    """What is only in a, only in b, and in both -- each deduplicated and sorted."""
    sa, sb = set(a), set(b)
    return {"only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}
