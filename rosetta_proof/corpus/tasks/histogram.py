def histogram(values, n_buckets):
    """Count values into n equal-width buckets spanning min..max."""
    if n_buckets <= 0:
        raise ValueError("n_buckets must be positive")
    if n_buckets > 10000:
        raise ValueError("n_buckets too large")
    if not values:
        return [0] * n_buckets
    lo, hi = min(values), max(values)
    counts = [0] * n_buckets
    if lo == hi:
        counts[0] = len(values)
        return counts
    width = (hi - lo) / n_buckets
    for v in values:
        idx = int((v - lo) / width)
        if idx >= n_buckets:
            idx = n_buckets - 1
        counts[idx] += 1
    return counts
