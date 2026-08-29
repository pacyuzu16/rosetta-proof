def top_n(nums, n):
    """Largest n values, descending."""
    return sorted(nums, reverse=True)[:n]

def wrap_index(i, n):
    """Index into a ring buffer of length n."""
    return i % n

def truncate(s, n):
    """First n characters."""
    return s[:n]

def round_half(x):
    """Round to nearest integer."""
    return round(x)
