export function paginate(totalItems, page, perPage) {
  // Slice bounds for a 1-indexed page of results.
  if (perPage <= 0) {
    throw new RangeError("per_page must be positive");
  }
  if (page < 1) {
    throw new RangeError("page must be >= 1");
  }
  const totalPages = Math.floor((totalItems + perPage - 1) / perPage);
  const start = (page - 1) * perPage;
  const end = Math.min(start + perPage, totalItems);
  return {
    start: start,
    end: end,
    total_pages: totalPages,
    has_next: page < totalPages,
  };
}