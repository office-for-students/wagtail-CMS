def build_breadcrumbs(items):
    """
    Validate and return a normalised breadcrumb trail.

    Each item must contain:
    - name
    - url
    - is_current
    """
    if not items:
        return []

    breadcrumbs = []

    for item in items:
        name = item.get("name")
        url = item.get("url")
        is_current = item.get("is_current", False)

        if not name or not url:
            raise ValueError(
                "Breadcrumb items require a name and URL."
            )

        breadcrumbs.append({
            "name": name,
            "url": url,
            "is_current": is_current,
        })

    return breadcrumbs