from CMS import translations

from breadcrumb.breadcrumbs import build_breadcrumbs

MAX_VISIBLE_SUBJECTS = 2
BREADCRUMB_SUBJECT_LEVEL = 3

def get_course_breadcrumbs(
        *,
        course,
        home_url,
        course_search_url,
        course_url,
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
    ]
    # TODO: use the subject directory API or map level in separate function
    subjects = course.get_subjects_by_level(BREADCRUMB_SUBJECT_LEVEL)

    subject_items = [
        {
            "name": subject.display_subject_name(),
            "url": None,
        }
        for subject in subjects
    ]

    if subject_items:
        if len(subject_items) == 1:
            subject_name = subject_items[0]["name"]
            hidden_subjects = []

        elif len(subject_items) == 2:
            conjunction = translations.term_for_key(
                key="and",
                language=language,
            )

            subject_name = (
                f"{subject_items[0]['name']} "
                f"{conjunction} "
                f"{subject_items[1]['name']}"
            )
            hidden_subjects = []

        else:
            hidden_subjects = subject_items[1:]

            more_word = translations.term_for_key(
                key="more",
                language=language,
            )

            subject_name = (
                f"{subject_items[0]['name']} "
                f"+{len(hidden_subjects)} {more_word}"
            )

        items.append({
            "name": subject_name,
            "url": None,
            "children": hidden_subjects,
            "more_count": len(hidden_subjects),
            "mobile_break_before": True,
        })

    items.append({
        "name": course.display_title(),
        "url": course_url,
        "is_current": True,
        "hide_on_mobile": True,
    })

    return build_breadcrumbs(items)
