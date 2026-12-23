from django.urls import reverse

from CMS.enums import enums
from CMS.settings.base import BASE_URL


def build_subject_directory_url(subject_code, language):
    if not subject_code:
        return None

    subject_path = reverse(
        "subject_directory",
        kwargs={"subject_code": subject_code},
    )

    language_prefix = (
        "/cy" if language == enums.languages.WELSH else ""
    )

    return f"{BASE_URL.rstrip('/')}{language_prefix}{subject_path}"
