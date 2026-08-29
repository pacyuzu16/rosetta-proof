def paginate(total_items, page, per_page):
    """Slice bounds for a 1-indexed page of results."""
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    if page < 1:
        raise ValueError("page must be >= 1")
    total_pages = (total_items + per_page - 1) // per_page
    start = (page - 1) * per_page
    end = min(start + per_page, total_items)
    return {"start": start, "end": end,
            "total_pages": total_pages, "has_next": page < total_pages}
