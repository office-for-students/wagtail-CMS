def build_breadcrumbs(items):
    """Validate and normalise a breadcrumb trail."""
    breadcrumbs = []

    for item in items:
        if not item:
            continue

        name = item.get("name")

        if not name:
            raise ValueError("Breadcrumb items require a name.")

        def normalise_subject(subject, subject_type):
            if not subject.get("name"):
                raise ValueError(
                    f"Breadcrumb {subject_type} require a name."
                )

            return {
                "name": subject["name"],
                "url": subject.get("url"),
            }

        children = [
            normalise_subject(child, "children")
            for child in item.get("children", [])
        ]

        subjects = [
            normalise_subject(subject, "subjects")
            for subject in item.get("subjects", [])
        ]

        first_subject = item.get("first_subject")

        if first_subject:
            first_subject = normalise_subject(
                first_subject,
                "first_subject",
            )

        breadcrumbs.append({
            "name": name,
            "url": item.get("url"),
            "is_current": bool(item.get("is_current", False)),
            "children": children,
            "subjects": subjects,
            "first_subject": first_subject,
            "conjunction": item.get("conjunction"),
            "more_label": item.get("more_label"),
            "more_count": item.get("more_count", 0),
            "mobile_break_before": bool(
                item.get("mobile_break_before", False)
            ),
            "hide_on_mobile": bool(
                item.get("hide_on_mobile", False)
            ),
        })

    if breadcrumbs:
        breadcrumbs[-1]["is_current"] = True

    return breadcrumbs
