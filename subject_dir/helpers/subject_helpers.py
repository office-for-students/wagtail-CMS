
from CMS.enums import enums
from subject_dir.storage import get_subjects_from_storage


def build_level_1_subject_title_map(subjects_data):
    return {
        subject["code"]: {
            "en": subject["english_label"],
            "cy": subject["welsh_label"],
        }
        for subject in subjects_data
        if str(subject["level"]) == "1"
    }


def get_subject_title(subject_code, language):
    subjects_data = get_subjects_from_storage()
    subject_title_map = build_level_1_subject_title_map(subjects_data)

    subject = subject_title_map.get(subject_code)

    if not subject:
        return None

    return subject.get(language) or subject.get(enums.languages.ENGLISH)
