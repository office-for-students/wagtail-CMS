def build_breadcrumb_json_ld(items, breadcrumb_id):
    """
    Build a Schema.org BreadcrumbList from ordered items.
    """

    if not items:
        return None

    breadcrumb_items = []

    for position, item in enumerate(items, start=1):
        name = item.get("name")
        url = item.get("url")

        if not name or not url:
            raise ValueError(
                "Breadcrumb items require a name and URL."
            )

        breadcrumb_items.append({
            "@type": "ListItem",
            "position": position,
            "name": name,
            "item": url,
        })

    return {
        "@type": "BreadcrumbList",
        "@id": breadcrumb_id,
        "itemListElement": breadcrumb_items,
    }
