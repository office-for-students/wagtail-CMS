from CMS.enums import enums
from subject_dir.storage import get_subjects_from_storage


def get_subject_code_at_level(subject_code, level):
    """Return a CAH code at the requested classification level."""
    try:
        level = int(level)
    except (TypeError, ValueError):
        return None

    if level not in (1, 2, 3) or not subject_code:
        return None

    code_parts = subject_code.split("-")

    if len(code_parts) < level:
        return None

    return "-".join(code_parts[:level])


def build_subject_title_map(subjects_data, level):
    """Build a code-to-translated-title map for one CAH level."""
    try:
        level = int(level)
    except (TypeError, ValueError):
        return {}

    if level not in (1, 2, 3):
        return {}

    return {
        subject["code"]: {
            enums.languages.ENGLISH: subject["english_label"],
            enums.languages.WELSH: subject["welsh_label"],
        }
        for subject in subjects_data
        if str(subject["level"]) == str(level)
    }


def get_subject_title(subject_code, language, subject_title_map):
    subject = subject_title_map.get(subject_code)

    if not subject:
        return None

    return (
            subject.get(language)
            or subject.get(enums.languages.ENGLISH)
    )


def get_subjects_at_level(subject_codes, level, language):
    """
    Resolve source subject codes to unique subjects at the requested
    CAH level, preserving their original order.
    """
    subjects_data = get_subjects_from_storage()
    title_map = build_subject_title_map(subjects_data, level)

    resolved_subjects = []
    seen_codes = set()

    for source_code in subject_codes:
        code = get_subject_code_at_level(source_code, level)

        if not code or code in seen_codes:
            continue

        seen_codes.add(code)

        name = get_subject_title(code, language, title_map)

        if name:
            resolved_subjects.append({
                "code": code,
                "name": name,
            })

    return resolved_subjects
