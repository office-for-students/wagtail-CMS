from django.test import TestCase

from structured_data.builders.page_builder import build_page_json_ld


class BuildPageJsonLdTests(TestCase):
    """Tests for building complete page JSON-LD graphs."""

    def test_builds_basic_page_graph(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        result = build_page_json_ld(
            page_url="https://example.com/course/",
            main_entity=main_entity,
        )

        self.assertEqual(
            result["@context"],
            "https://schema.org",
        )

        self.assertEqual(len(result["@graph"]), 2)

        self.assertEqual(
            result["@graph"][0],
            main_entity,
        )

        page = result["@graph"][1]

        self.assertEqual(page["@type"], "WebPage")

        self.assertEqual(
            page["@id"],
            "https://example.com/course#WebPage",
        )

        self.assertEqual(
            page["mainEntity"],
            {"@id": "https://example.com/course#course"},
        )

        self.assertEqual(
            page["name"],
            "Computer Science",
        )

    def test_uses_custom_page_type_and_title(self):
        main_entity = {
            "@type": "CollegeOrUniversity",
            "@id": "https://example.com#institution",
            "name": "Example University",
        }

        result = build_page_json_ld(
            page_url="https://example.com/",
            main_entity=main_entity,
            page_type="AboutPage",
            page_title="About Example University",
        )

        page = result["@graph"][-1]

        self.assertEqual(page["@type"], "AboutPage")

        self.assertEqual(
            page["@id"],
            "https://example.com#AboutPage",
        )

        self.assertEqual(
            page["name"],
            "About Example University",
        )

    def test_includes_additional_entities(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        institution = {
            "@type": "CollegeOrUniversity",
            "@id": "https://example.com#institution",
            "name": "Example University",
        }

        result = build_page_json_ld(
            page_url="https://example.com/course/",
            main_entity=main_entity,
            entities=[institution],
        )

        self.assertEqual(
            result["@graph"],
            [
                main_entity,
                institution,
                {
                    "@type": "WebPage",
                    "@id": "https://example.com/course#WebPage",
                    "url": "https://example.com/course/",
                    "name": "Computer Science",
                    "mainEntity": {
                        "@id": "https://example.com/course#course",
                    },
                },
            ],
        )

    def test_includes_mentions_and_page_language(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        mentions = [
            {
                "@id": "https://example.com#institution",
            },
        ]

        result = build_page_json_ld(
            page_url="https://example.com/course/",
            main_entity=main_entity,
            mentions=mentions,
            page_language="en-GB",
        )

        page = result["@graph"][-1]

        self.assertEqual(page["mentions"], mentions)
        self.assertEqual(page["inLanguage"], "en-GB")

    def test_includes_breadcrumb_in_graph(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        breadcrumbs = [
            {
                "name": "Home",
                "url": "https://example.com/",
            },
            {
                "name": "Courses",
                "url": "https://example.com/courses/",
            },
        ]

        result = build_page_json_ld(
            page_url="https://example.com/course/",
            main_entity=main_entity,
            breadcrumb_items=breadcrumbs,
        )

        self.assertEqual(len(result["@graph"]), 3)

        breadcrumb = result["@graph"][1]
        page = result["@graph"][2]

        self.assertEqual(
            breadcrumb["@type"],
            "BreadcrumbList",
        )

        self.assertEqual(
            breadcrumb["@id"],
            "https://example.com/course#breadcrumb",
        )

        self.assertEqual(
            page["breadcrumb"],
            {
                "@id": "https://example.com/course#breadcrumb",
            },
        )

    def test_omits_breadcrumb_when_items_are_empty(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        result = build_page_json_ld(
            page_url="https://example.com/course/",
            main_entity=main_entity,
            breadcrumb_items=[],
        )

        page = result["@graph"][-1]

        self.assertNotIn("breadcrumb", page)
        self.assertEqual(len(result["@graph"]), 2)

    def test_raises_error_when_main_entity_is_not_a_dictionary(self):
        with self.assertRaisesMessage(
                TypeError,
                "main_entity must be a dictionary.",
        ):
            build_page_json_ld(
                page_url="https://example.com/course/",
                main_entity="Computer Science",
            )

    def test_raises_error_when_main_entity_has_no_id(self):
        main_entity = {
            "@type": "Course",
            "name": "Computer Science",
        }

        with self.assertRaisesMessage(
                ValueError,
                "The main entity must contain an @id.",
        ):
            build_page_json_ld(
                page_url="https://example.com/course/",
                main_entity=main_entity,
            )

    def test_raises_error_when_graph_contains_duplicate_ids(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        duplicate_entity = {
            "@type": "Organization",
            "@id": "https://example.com/course#course",
            "name": "Example Organisation",
        }

        with self.assertRaisesMessage(
                ValueError,
                "Duplicate entity @id found in JSON-LD graph.",
        ):
            build_page_json_ld(
                page_url="https://example.com/course/",
                main_entity=main_entity,
                entities=[duplicate_entity],
            )

    def test_raises_error_when_breadcrumb_is_invalid(self):
        main_entity = {
            "@type": "Course",
            "@id": "https://example.com/course#course",
            "name": "Computer Science",
        }

        breadcrumbs = [
            {
                "name": "Home",
                # URL deliberately missing
            },
        ]

        with self.assertRaises(ValueError):
            build_page_json_ld(
                page_url="https://example.com/course/",
                main_entity=main_entity,
                breadcrumb_items=breadcrumbs,
            )
