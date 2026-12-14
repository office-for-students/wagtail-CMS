def build_breadcrumbs(items):
    """
    Validate and normalise a breadcrumb trail.
    """
    breadcrumbs = []

    for item in items:
        if not item:
            continue

        name = item.get("name")

        if not name:
            raise ValueError("Breadcrumb items require a name.")

        children = []

        for child in item.get("children", []):
            if not child.get("name"):
                raise ValueError("Breadcrumb children require a name.")

            children.append({
                "name": child["name"],
                "url": child.get("url"),
            })

        breadcrumbs.append({
            "name": name,
            "url": item.get("url"),
            "is_current": bool(item.get("is_current", False)),
            "children": children,
            "more_count": item.get("more_count", 0),
        })

    if breadcrumbs:
        breadcrumbs[-1]["is_current"] = True

    return breadcrumbs
