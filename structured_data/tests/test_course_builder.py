from django.test import TestCase
from structured_data.builders.course_builder import build_course_json_ld

from types import SimpleNamespace


class BuildCourseJsonLdTests(TestCase):
    """Tests for building course structured data."""

    def test_builds_course_with_required_fields(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
        )

        result = build_course_json_ld(
            course,
            "https://example.com/#institution",
            "https://example.com/courses/computer-science/",
        )

        self.assertEqual(result["@type"], "Course")
        self.assertEqual(
            result["@id"],
            "https://example.com/courses/computer-science#course",
        )
        self.assertEqual(
            result["url"],
            "https://example.com/courses/computer-science/",
        )
        self.assertEqual(result["name"], "Computer Science")

        self.assertEqual(
            result["provider"],
            {"@id": "https://example.com/#institution"},
        )

    def test_omits_provider_when_institution_id_is_missing(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertNotIn("provider", result)

    def test_includes_qualification(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            qualification=SimpleNamespace(
                label="Bachelor of Science",
            ),
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["educationalCredentialAwarded"],
            "Bachelor of Science",
        )

    def test_includes_subjects_and_subject_codes(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            subject_names=[
                SimpleNamespace(
                    display_subject_name=lambda: "Computing",
                    code="100",
                ),
                SimpleNamespace(
                    display_subject_name=lambda: "Mathematics",
                    code=None,
                ),
                SimpleNamespace(
                    display_subject_name=lambda: None,
                    code="200",
                ),
            ],
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["about"],
            [
                {
                    "@type": "DefinedTerm",
                    "name": "Computing",
                    "termCode": "100",
                },
                {
                    "@type": "DefinedTerm",
                    "name": "Mathematics",
                },
            ],
        )

    def test_includes_related_course_pages(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            course_links={
                "overview": [
                    SimpleNamespace(
                        label="Course overview",
                        link="https://example.com/overview/",
                    ),
                ],
                "careers": [
                    SimpleNamespace(
                        label="Career prospects",
                        link="https://example.com/careers/",
                    ),
                ],
            },
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["subjectOf"],
            [
                {
                    "@type": "WebPage",
                    "name": "Course overview",
                    "url": "https://example.com/overview/",
                },
                {
                    "@type": "WebPage",
                    "name": "Career prospects",
                    "url": "https://example.com/careers/",
                },
            ],
        )

    def test_includes_course_modes_and_location(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            mode=SimpleNamespace(label="Full-time"),
            distance_learning=SimpleNamespace(code="0"),
            locations=[
                SimpleNamespace(
                    display_name=lambda: "London Campus",
                    latitude="51.5074",
                    longitude="-0.1278",
                ),
            ],
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        instance = result["hasCourseInstance"][0]

        self.assertEqual(
            instance["courseMode"],
            ["Full-time", "On-campus"],
        )

        self.assertEqual(
            instance["location"]["name"],
            "London Campus",
        )

        self.assertEqual(
            instance["location"]["geo"],
            {
                "@type": "GeoCoordinates",
                "latitude": 51.5074,
                "longitude": -0.1278,
            },
        )

    def test_includes_distance_learning_mode(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            distance_learning=SimpleNamespace(code="1"),
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["hasCourseInstance"],
            [
                {
                    "@type": "CourseInstance",
                    "courseMode": ["Distance learning"],
                },
            ],
        )

    def test_includes_course_instance_without_location(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            mode=SimpleNamespace(label="Part-time"),
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["hasCourseInstance"],
            [
                {
                    "@type": "CourseInstance",
                    "courseMode": ["Part-time"],
                },
            ],
        )

    def test_includes_course_duration(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            length=SimpleNamespace(code="3"),
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(result["timeRequired"], "P3Y")

    def test_omits_invalid_or_zero_course_duration(self):
        for length_code in ["0", "invalid"]:
            with self.subTest(length_code=length_code):
                course = SimpleNamespace(
                    display_title=lambda: "Computer Science",
                    length=SimpleNamespace(code=length_code),
                )

                result = build_course_json_ld(
                    course,
                    None,
                    "https://example.com/course/",
                )

                self.assertNotIn("timeRequired", result)

    def test_includes_additional_course_attributes(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            year_abroad=SimpleNamespace(
                label="Available",
                code="1",
            ),
            sandwich_year=SimpleNamespace(
                label="Optional",
                code="1",
            ),
            foundation_year=SimpleNamespace(
                label="Not available",
                code="0",
            ),
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertEqual(
            result["additionalProperty"],
            [
                {
                    "@type": "PropertyValue",
                    "name": "Year abroad",
                    "value": "Available",
                },
                {
                    "@type": "PropertyValue",
                    "name": "Sandwich year",
                    "value": "Optional",
                },
            ],
        )

    def test_omits_optional_fields_when_no_data_available(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        self.assertNotIn("provider", result)
        self.assertNotIn("educationalCredentialAwarded", result)
        self.assertNotIn("about", result)
        self.assertNotIn("subjectOf", result)
        self.assertNotIn("hasCourseInstance", result)
        self.assertNotIn("timeRequired", result)
        self.assertNotIn("additionalProperty", result)

    def test_handles_location_without_coordinates(self):
        course = SimpleNamespace(
            display_title=lambda: "Computer Science",
            locations=[
                SimpleNamespace(
                    display_name=lambda: "London Campus",
                    latitude=None,
                    longitude=None,
                ),
            ],
        )

        result = build_course_json_ld(
            course,
            None,
            "https://example.com/course/",
        )

        instance = result["hasCourseInstance"][0]

        self.assertEqual(
            instance["location"],
            {
                "@type": "Place",
                "name": "London Campus",
            },
        )
