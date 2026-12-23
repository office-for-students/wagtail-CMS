from CMS import translations

from breadcrumb.breadcrumbs import build_breadcrumbs


def get_subject_breadcrumbs(
        *,
        subject_name,
        subject_url,
        home_url,
        course_search_url,
        language,
):
    items = [
        {
            "name": translations.term_for_key(
                key="Home",
                language=language,
            ),
            "url": home_url,
        },
        {
            "name": translations.term_for_key(
                key="Course search",
                language=language,
            ),
            "url": course_search_url,
        },
        {
            "name": subject_name,
            "url": subject_url,
            "is_current": True,
        },
    ]

    return build_breadcrumbs(items)
