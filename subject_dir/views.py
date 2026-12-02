import json
import logging

from django.shortcuts import render
from pydantic import ValidationError

from CMS.enums import enums
from core.models import NonWagtailPage
from core.utils import (
    get_language,
)
from subject_dir.models import SubjectDirectoryResponse


def subject_directory(request, subject_code: str, language: str = enums.languages.ENGLISH):
    """View for subject directory for a given subject code"""
    page = NonWagtailPage()
    page.language = language

    response = get_response_for_subject_code(subject_code)

    lang = get_language(request.path)
    context = {
        "subject_title": getattr(response.subject, lang),
        "lang": language,
        "page": page,
    }
    return render(request, "subject_dir/subject_directory_base.html", context=context)


def get_response_for_subject_code(subject_code: str) -> SubjectDirectoryResponse:
    # Temporary test response
    with open(".local/subject_dir_response.temp.json", "r") as file:
        content = json.load(file)

    try:
        return SubjectDirectoryResponse.model_validate(content)
    except ValidationError as e:
        # The upstream API changed or returned something unexpected
        logging.error(f"Badly formed subject directory response: {str(e)}")
        raise
