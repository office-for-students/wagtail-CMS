from django.test import TestCase

from structured_data.builders.breadcrumb_builder import build_breadcrumb_json_ld


class BuildBreadcrumbJsonLdTests(TestCase):
    """Tests for building breadcrumb structured data."""

    def test_builds_breadcrumb_with_multiple_items(self):
        items = [
            {
                "name": "Home",
                "url": "https://example.com/",
            },
            {
                "name": "Research",
                "url": "https://example.com/research/",
            },
            {
                "name": "Climate",
                "url": "https://example.com/research/climate/",
            },
        ]

        breadcrumb_id = "https://example.com/research/climate/#breadcrumb"

        result = build_breadcrumb_json_ld(
            items,
            breadcrumb_id,
        )

        self.assertEqual(
            result["@type"],
            "BreadcrumbList",
        )

        self.assertEqual(
            result["@id"],
            breadcrumb_id,
        )

        self.assertEqual(
            len(result["itemListElement"]),
            3,
        )

        self.assertEqual(
            result["itemListElement"][0],
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": "https://example.com/",
            },
        )

        self.assertEqual(
            result["itemListElement"][2]["position"],
            3,
        )

    def test_returns_none_when_items_are_empty(self):
        result = build_breadcrumb_json_ld(
            [],
            "https://example.com/#breadcrumb",
        )

        self.assertIsNone(result)

    def test_raises_error_when_name_is_missing(self):
        items = [
            {
                "url": "https://example.com/",
            },
        ]

        with self.assertRaisesMessage(
            ValueError,
            "Breadcrumb items require a name and URL.",
        ):
            build_breadcrumb_json_ld(
                items,
                "https://example.com/#breadcrumb",
            )

    def test_raises_error_when_url_is_missing(self):
        items = [
            {
                "name": "Home",
            },
        ]

        with self.assertRaisesMessage(
            ValueError,
            "Breadcrumb items require a name and URL.",
        ):
            build_breadcrumb_json_ld(
                items,
                "https://example.com/#breadcrumb",
            )

