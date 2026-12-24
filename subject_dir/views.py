import json
import logging

from datetime import datetime

from breadcrumb.subject_breadcrumb import get_subject_breadcrumbs

from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils.formats import date_format
from home.models import HomePage

from pydantic import ValidationError

from CMS.enums import enums
from CMS.settings.base import BASE_URL
from core.helpers.url_helpers import get_course_search_url
from core.models import NonWagtailPage
from core.utils import get_page_for_language

from structured_data.builders.subject_builder import build_subject_json_ld
from structured_data.builders.page_builder import build_page_json_ld
from structured_data.serialiser import serialise_json_ld
from subject_dir.helpers.constants import SUBJECT_LEVEL

from subject_dir.helpers.subject_helpers import (
    build_subject_title_map,
    get_subject_title,
)

from subject_dir.models import (
    SubjectDirCourse,
    SubjectDirCourseMin,
    SubjectDirResponse,
)
from subject_dir.storage import get_subjects_from_storage


def subject_directory(
        request,
        subject_code: str,
        language: str = enums.languages.ENGLISH,
):
    """View for subject directory for a given subject code"""

    subjects_data = get_subjects_from_storage()

    subject_title_map = build_subject_title_map(
        subjects_data,
        SUBJECT_LEVEL,
    )

    subject_title = get_subject_title(
        subject_code,
        language,
        subject_title_map,
    )

    if not subject_title:
        raise Http404("Subject not found")

    response = get_response_for_subject_code(subject_code)

    page = NonWagtailPage()
    page.language = language
    page.search_description = (f"View a list of all university courses in "
                               f"{subject_title} on DiscoverUni using official UK data")

    url_prefix = "/cy" if language == enums.languages.ENGLISH else ""
    translated_url = url_prefix + reverse('subject_directory', args=[subject_code])

    courses = build_subject_directory_courses(
        response.data,
        response.keys,
        language,
    )
    last_updated = response.lastUpdated
    last_updated_date = datetime.strptime(last_updated, "%Y%m%d%H%M%S")
    last_updated_text = date_format(last_updated_date, "jS F Y")


    context = {
        "subject_title": subject_title,
        "last_updated": last_updated_text,
        "courses": courses,
        "lang": language,
        "page": page,
        "translated_url": translated_url,
    }

    # Resolve the subject page's canonical URL.
    page_url = request.build_absolute_uri(request.path)

    # Resolve the Home page.
    home_page = get_page_for_language(
        language,
        HomePage.objects.all(),
    )

    home_url = (
        request.build_absolute_uri(home_page.get_url(request))
        if home_page else None
    )

    # Resolve the Course search URL.
    course_search_url = get_course_search_url(request, language)

    # Build visible breadcrumbs.
    breadcrumbs = get_subject_breadcrumbs(
        subject_name=subject_title,
        subject_url=page_url,
        home_url=home_url,
        course_search_url=course_search_url,
        language=language,
    )

    context["breadcrumbs"] = breadcrumbs

    # Build the subject and course structured data.
    subject_data = build_subject_json_ld(
        subject_code=subject_code,
        subject_name=subject_title,
        courses=courses,
        page_url=page_url,
    )

    # Build the complete WebPage JSON-LD graph.
    page_data = build_page_json_ld(
        page_url=page_url,
        page_title=subject_title,
        main_entity=subject_data["main_entity"],
        entities=subject_data["entities"],
        breadcrumb_items=breadcrumbs,
        page_language=language,
    )

    context["structured_data"] = serialise_json_ld(page_data)

    return render(request, "subject_dir/subject_directory_base.html", context=context)


def get_response_for_subject_code(subject_code: str) -> SubjectDirResponse:
    """Calls subject API for a response of all courses for the given subject"""
    # Temporary test response
    with open(".local/subject_dir_response.temp.json", "r") as file:
        content = json.load(file)

    try:
        return SubjectDirResponse.model_validate(content)
    except ValidationError as e:
        # The upstream API changed or returned something unexpected
        logging.error(f"Badly formed subject directory response: {str(e)}")
        raise


def build_subject_directory_courses(
        course_data: list[SubjectDirCourseMin],
        keys_map: dict[str, str],
        lang: enums.languages,
) -> list[SubjectDirCourse]:
    """Generates a list of courses given a response from the subject directory API
    and a language"""
    courses: list[SubjectDirCourse] = []

    for data in course_data:
        key_identifier = keys_map["identifier_c"]
        key_title = keys_map[f"title_{lang}"]
        key_title_english = keys_map["title_en"]
        key_institution = keys_map[f"institution_name_{lang}"]
        key_institution_english = keys_map["institution_name_en"]
        key_length = keys_map["length_of_course"]

        identifier = getattr(data, key_identifier)
        title = getattr(data, key_title)
        institution = getattr(data, key_institution)
        length = getattr(data, key_length)
        institution_id, course_id, mode = identifier.split("/")

        # Get English parameters if there is no Welsh, as a fallback
        if title is None:
            title = getattr(data, key_title_english)
        if institution is None:
            institution = getattr(data, key_institution_english)

        url = build_du_link_for_course(
            institution_id=institution_id,
            course_id=course_id,
            kis_mode=mode,
            lang=lang,
        )

        course = {
            "title": title,
            "institution": institution,
            "length": length,
            "mode": mode,
            "url": url,
        }
        valid_course = SubjectDirCourse.model_validate(course)
        courses.append(valid_course)

    return courses


def build_du_link_for_course(
        institution_id: str,
        course_id: str,
        kis_mode: str,
        lang: enums.languages,
) -> str:
    """Builds a DU link from a course identifier"""
    lang_url = "/cy" if lang == enums.languages.WELSH else ""
    course_details_path = reverse(
        viewname="courses_detail",
        kwargs={
            "institution_id": institution_id,
            "course_id": course_id,
            "kis_mode": kis_mode,
        },
    )
    return f"{BASE_URL}{lang_url}{course_details_path}"
