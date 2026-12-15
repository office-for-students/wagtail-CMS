from django.test import TestCase
from structured_data.builders.subject_builder import build_subject_json_ld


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
            {
                "name": "Computer Science",
                "url": "https://example.com/courses/computing/",
            },
            {
                "name": "Software Engineering",
                "url": "https://example.com/courses/software/",
            },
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

        self.assertEqual(
            course_list["about"],
            {
                "@id": "https://example.com/subjects/computing#subject",
            },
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
                },
            },
        )

        self.assertEqual(
            course_list["itemListElement"][1]["position"],
            2,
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
                {
                    "name": "Computer Science",
                    "url": "https://example.com/courses/computing////",
                },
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

    def test_raises_error_when_course_name_is_missing(self):
        courses = [
            {
                "url": "https://example.com/courses/computing/",
            },
        ]

        with self.assertRaises(KeyError):
            build_subject_json_ld(
                subject_code="100",
                subject_name="Computing",
                courses=courses,
                page_url="https://example.com/subjects/computing/",
            )

    def test_raises_error_when_course_url_is_missing(self):
        courses = [
            {
                "name": "Computer Science",
            },
        ]

        with self.assertRaises(KeyError):
            build_subject_json_ld(
                subject_code="100",
                subject_name="Computing",
                courses=courses,
                page_url="https://example.com/subjects/computing/",
            )
