import json

from django.test import TestCase
from django.utils.safestring import SafeString
from structured_data.serialiser import serialise_json_ld

class SerialiseJsonLdTests(TestCase):
    """Tests for serialising JSON-LD data."""

    def test_serialises_dictionary_to_json(self):
        data = {
            "@type": "WebPage",
            "name": "Test page",
        }

        result = serialise_json_ld(data)

        self.assertEqual(
            json.loads(result),
            data,
        )

    def test_returns_safe_string(self):
        data = {"@type": "WebPage"}

        result = serialise_json_ld(data)

        self.assertIsInstance(result, SafeString)

    def test_escapes_html_sensitive_characters(self):
        data = {
            "name": "<script>alert('test')</script>",
            "description": "Research & data",
        }

        result = serialise_json_ld(data)

        self.assertNotIn("<script>", result)
        self.assertNotIn("</script>", result)
        self.assertIn("\\u003C", result)
        self.assertIn("\\u003E", result)
        self.assertIn("\\u0026", result)

        # The escaped JSON should still be valid JSON.
        decoded = json.loads(result)

        self.assertEqual(
            decoded["name"],
            "<script>alert('test')</script>",
        )

    def test_rejects_nan_values(self):
        data = {
            "value": float("nan"),
        }

        with self.assertRaises(ValueError):
            serialise_json_ld(data)

