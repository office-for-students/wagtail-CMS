from django.test import TestCase

from structured_data.builders.dataset_builder import build_dataset_json_ld


class BuildDatasetJsonLdTests(TestCase):
    """Tests for building dataset structured data."""

    def test_builds_dataset_with_required_fields(self):
        result = build_dataset_json_ld(
            page_url="https://example.com/datasets/climate/",
            name="Climate Dataset",
        )

        self.assertEqual(result["@type"], "Dataset")

        self.assertEqual(
            result["@id"],
            "https://example.com/datasets/climate#dataset",
        )

        self.assertEqual(
            result["url"],
            "https://example.com/datasets/climate/",
        )

        self.assertEqual(
            result["name"],
            "Climate Dataset",
        )

        self.assertEqual(
            result["isPartOf"],
            {
                "@id": "https://example.com/datasets/climate#webpage",
            },
        )

    def test_builds_dataset_with_optional_fields(self):
        result = build_dataset_json_ld(
            page_url="https://example.com/datasets/climate/",
            name="Climate Dataset",
            description="A dataset about climate change.",
            dataset_id="climate-data",
            about_id="https://example.com/topics/climate/",
            variables_measured=["Temperature", "Rainfall"],
            temporal_coverage="2020/2025",
        )

        self.assertEqual(
            result["description"],
            "A dataset about climate change.",
        )

        self.assertEqual(
            result["about"],
            {
                "@id": "https://example.com/topics/climate/",
            },
        )

        self.assertEqual(
            result["variableMeasured"],
            ["Temperature", "Rainfall"],
        )

        self.assertEqual(
            result["temporalCoverage"],
            "2020/2025",
        )

        self.assertEqual(
            result["@id"],
            "https://example.com/datasets/climate#climate-data",
        )

    def test_removes_trailing_slash_when_building_ids(self):
        result = build_dataset_json_ld(
            page_url="https://example.com/datasets/climate////",
            name="Climate Dataset",
        )

        self.assertEqual(
            result["@id"],
            "https://example.com/datasets/climate#dataset",
        )

        self.assertEqual(
            result["isPartOf"]["@id"],
            "https://example.com/datasets/climate#webpage",
        )

    def test_omits_optional_fields_when_not_provided(self):
        result = build_dataset_json_ld(
            page_url="https://example.com/datasets/climate/",
            name="Climate Dataset",
        )

        self.assertNotIn("description", result)
        self.assertNotIn("about", result)
        self.assertNotIn("variableMeasured", result)
        self.assertNotIn("temporalCoverage", result)
