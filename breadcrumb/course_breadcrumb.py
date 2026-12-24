from CMS import translations

from breadcrumb.breadcrumbs import build_breadcrumbs
from subject_dir.helpers.constants import SUBJECT_LEVEL
from subject_dir.helpers.subject_helpers import get_subjects_at_level
from subject_dir.helpers.url_helpers import build_subject_directory_url

MAX_VISIBLE_SUBJECTS = 2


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

    subject_codes = [
        subject.code
        for subject in course.subject_names
    ]

    subjects = get_subjects_at_level(
        subject_codes=subject_codes,
        level=SUBJECT_LEVEL,
        language=language,
    )

    subject_items = [
        {
            "name": subject["name"],
            "url": build_subject_directory_url(
                subject["code"],
                language,
            ),
        }
        for subject in subjects
    ]

    if subject_items:
        subject_breadcrumb = {
            "name": subject_items[0]["name"],
            "mobile_break_before": True,
        }

        if len(subject_items) <= MAX_VISIBLE_SUBJECTS:
            subject_breadcrumb["subjects"] = subject_items

            if len(subject_items) == 2:
                subject_breadcrumb["conjunction"] = (
                    translations.term_for_key(
                        key="and",
                        language=language,
                    )
                )
        else:
            hidden_subjects = subject_items[MAX_VISIBLE_SUBJECTS - 1:]

            more_word = translations.term_for_key(
                key="more",
                language=language,
            )

            subject_breadcrumb.update({
                "first_subject": subject_items[0],
                "children": hidden_subjects,
                "more_label": (
                    f"+{len(hidden_subjects)} {more_word}"
                ),
                "more_count": len(hidden_subjects),
            })

        items.append(subject_breadcrumb)

    items.append({
        "name": course.display_title(),
        "url": course_url,
        "is_current": True,
        "hide_on_mobile": True,
    })

    return build_breadcrumbs(items)
