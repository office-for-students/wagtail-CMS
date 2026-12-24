from django.test import TestCase
from pydantic import ValidationError
from structured_data.builders.subject_builder import build_subject_json_ld
from subject_dir.models import SubjectDirCourse


class BuildSubjectJsonLdTests(TestCase):
    """Tests for building subject structured data."""

    def test_builds_subject_with_required_fields(self):
        result = build_subject_json_ld(
            subject_code="100",
            subject_name="Computer Science",
            courses=[],
            page_url="https://example.com/subjects/computing/",
        )

        subject = result["main_entity"]

        self.assertEqual(subject["@type"], "DefinedTerm")

        self.assertEqual(
            subject["@id"],
            "https://example.com/subjects/computing#subject",
        )

        self.assertEqual(
            subject["url"],
            "https://example.com/subjects/computing/",
        )

        self.assertEqual(subject["name"], "Computer Science")
        self.assertEqual(subject["termCode"], "100")

        self.assertEqual(result["entities"], [])

    def test_builds_course_list(self):
        courses = [
            SubjectDirCourse(
                title="Computer Science",
                url="https://example.com/courses/computing/",
                institution="Example Institution",
                mode="Full-time"
            ),
            SubjectDirCourse(
                title="Software Engineering",
                url="https://example.com/courses/software/",
                institution="Example Institution",
                mode="Part-time"
            ),
        ]

        result = build_subject_json_ld(
            subject_code="100",
            subject_name="Computing",
            courses=courses,
            page_url="https://example.com/subjects/computing/",
        )

        course_list = result["entities"][0]

        self.assertEqual(course_list["@type"], "ItemList")

        self.assertEqual(
            course_list["@id"],
            "https://example.com/subjects/computing#course-list",
        )

        self.assertEqual(
            course_list["name"],
            "Courses in this subject",
        )

        self.assertEqual(course_list["numberOfItems"], 2)

        self.assertEqual(
            course_list["itemListElement"][0],
            {
                "@type": "ListItem",
                "position": 1,
                "item": {
                    "@type": "Course",
                    "@id": "https://example.com/courses/computing#course",
                    "url": "https://example.com/courses/computing/",
                    "name": "Computer Science",
                    "provider": "Example Institution",
                    "courseMode": "Full-time",
                },
            },
        )

        second_course = course_list["itemListElement"][1]

        self.assertEqual(second_course["position"], 2)
        self.assertEqual(
            second_course["item"]["provider"],
            "Example Institution",
        )
        self.assertEqual(
            second_course["item"]["courseMode"],
            "Part-time",
        )

    def test_returns_no_course_list_when_courses_are_empty(self):
        result = build_subject_json_ld(
            subject_code="100",
            subject_name="Computing",
            courses=[],
            page_url="https://example.com/subjects/computing/",
        )

        self.assertEqual(result["entities"], [])

    def test_removes_trailing_slashes_from_generated_ids(self):
        result = build_subject_json_ld(
            subject_code="100",
            subject_name="Computing",
            courses=[
                SubjectDirCourse(
                    title="Computer Science",
                    url="https://example.com/courses/computing////",
                    institution="Example Institution",
                    mode="Full-time"
                ),
            ],
            page_url="https://example.com/subjects/computing////",
        )

        self.assertEqual(
            result["main_entity"]["@id"],
            "https://example.com/subjects/computing#subject",
        )

        self.assertEqual(
            result["entities"][0]["@id"],
            "https://example.com/subjects/computing#course-list",
        )

        self.assertEqual(
            result["entities"][0]["itemListElement"][0]["item"]["@id"],
            "https://example.com/courses/computing#course",
        )

    def test_raises_error_when_course_title_is_missing(self):
        with self.assertRaises(ValidationError):
            course = SubjectDirCourse(
                url="https://example.com/courses/computing/",
                institution="Example Institution",
                mode="Full-time",
            )

            build_subject_json_ld(
                subject_code="100",
                subject_name="Computing",
                courses=[course],
                page_url="https://example.com/subjects/computing/",
            )

    def test_raises_error_when_course_url_is_missing(self):
        with self.assertRaises(ValidationError):
            course = SubjectDirCourse(
                title="Computer Science",
                institution="Example Institution",
                mode="Full-time",
            )

            build_subject_json_ld(
                subject_code="100",
                subject_name="Computing",
                courses=[course],
                page_url="https://example.com/subjects/computing/",
            )
