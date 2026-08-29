import unicodedata


def slugify(title):
    """URL slug: lowercased, accents stripped, runs of punctuation collapsed."""
    decomposed = unicodedata.normalize("NFKD", title)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    out = [ch if ch.isalnum() else "-" for ch in stripped.lower()]
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")
