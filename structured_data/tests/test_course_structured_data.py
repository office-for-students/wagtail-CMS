from types import SimpleNamespace

from structured_data.builders.course_builder import build_course_json_ld


def test_build_course_json_ld():
    institution_name = "The Example University"

    course = SimpleNamespace(
        display_title=lambda: "BSc Accounting",
        institution_name="The Example University",
        mode=SimpleNamespace(label="Full-time"),
    )

    page_url = "https://www.discoveruni.gov.uk/course/example/"

    result = build_course_json_ld(
        course=course,
        institution_name=institution_name,
        page_url=page_url
    )

    assert result["@context"] == "https://schema.org"
    assert result["@type"] == "Course"
    assert result["@id"] == f"{page_url}#course"
    assert result["url"] == page_url
    assert result["name"] == "BSc Accounting"

    assert result["provider"]["name"] == "The Example University"
    assert result["provider"]["@type"] == "CollegeOrUniversity"

    assert result["courseMode"] == "Full-time"


def test_build_course_json_ld_without_institution():
    course = SimpleNamespace(
        display_title=lambda: "BSc Accounting",
        institution_name=None,
        mode=SimpleNamespace(label="Full-time"),
    )

    result = build_course_json_ld(
        course=course,
        institution_name=None,
        page_url="https://www.discoveruni.gov.uk/course/example/"
    )

    assert "provider" not in result


def test_build_course_json_ld_without_mode():
    course = SimpleNamespace(
        display_title=lambda: "BSc Accounting",
        institution_name="The Example University",
        mode=None,
    )

    result = build_course_json_ld(
        course=course,
        institution_name="The Example University",
        page_url="https://www.discoveruni.gov.uk/course/example/"
    )

    assert "courseMode" not in result


def test_build_course_json_ld_without_mode_label():
    course = SimpleNamespace(
        display_title=lambda: "BSc Accounting",
        mode=SimpleNamespace(label=""),
    )

    result = build_course_json_ld(
        course=course,
        institution_name="Example University",
        page_url="https://www.discoveruni.gov.uk/course/example/",
    )

    assert "courseMode" not in result


def test_build_course_json_ld_without_institution_name():
    course = SimpleNamespace(
        display_title=lambda: "BSc Accounting",
        mode=None,
    )

    result = build_course_json_ld(
        course=course,
        institution_name="",
        page_url="https://www.discoveruni.gov.uk/course/example/",
    )

    assert "provider" not in result
