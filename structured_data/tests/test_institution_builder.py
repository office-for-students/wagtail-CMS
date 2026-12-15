from django.test import TestCase
from structured_data.builders.institution_builder import build_institution_json_ld

from types import SimpleNamespace



class BuildInstitutionJsonLdTests(TestCase):
    """Tests for building institution structured data."""

    def test_builds_institution_with_required_fields(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertEqual(
            result["@type"],
            "CollegeOrUniversity",
        )

        self.assertEqual(
            result["@id"],
            "https://example.com#institution",
        )

        self.assertEqual(
            result["name"],
            "Example University",
        )

        self.assertEqual(result["url"], "https://example.com/")

    def test_includes_website_and_ukprn(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website="https://university.example.com/",
            pub_ukprn="12345678",
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertEqual(
            result["sameAs"],
            "https://university.example.com/",
        )

        self.assertEqual(
            result["identifier"],
            {
                "@type": "PropertyValue",
                "propertyID": "UKPRN",
                "value": "12345678",
            },
        )

    def test_includes_contact_details(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
            contact_details=SimpleNamespace(
                address="London, United Kingdom",
                phone_number="020 1234 5678",
            ),
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertEqual(
            result["address"],
            "London, United Kingdom",
        )

        self.assertEqual(
            result["telephone"],
            "020 1234 5678",
        )

    def test_includes_number_of_courses(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
            total_number_of_courses=250,
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertIn(
            {
                "@type": "PropertyValue",
                "name": "Number of courses",
                "value": 250,
            },
            result["additionalProperty"],
        )

    def test_includes_tef_ratings_and_outcome_url(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
            tef_outcome={
                "overall_rating": "Gold",
                "student_experience_rating": "Silver",
                "student_outcomes_rating": "Gold",
                "outcome_url": "https://example.com/tef/",
            },
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertEqual(
            result["subjectOf"],
            {
                "@type": "WebPage",
                "name": "Teaching Excellence Framework (TEF) outcome",
                "url": "https://example.com/tef/",
            },
        )

        self.assertEqual(
            result["additionalProperty"],
            [
                {
                    "@type": "PropertyValue",
                    "name": "TEF overall rating",
                    "value": "Gold",
                },
                {
                    "@type": "PropertyValue",
                    "name": "TEF student experience rating",
                    "value": "Silver",
                },
                {
                    "@type": "PropertyValue",
                    "name": "TEF student outcomes rating",
                    "value": "Gold",
                },
            ],
        )

    def test_omits_optional_fields_when_not_available(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertNotIn("sameAs", result)
        self.assertNotIn("identifier", result)
        self.assertNotIn("address", result)
        self.assertNotIn("telephone", result)
        self.assertNotIn("additionalProperty", result)
        self.assertNotIn("subjectOf", result)

    def test_ignores_invalid_tef_data(self):
        institution = SimpleNamespace(
            pub_ukprn_name="Example University",
            website=None,
            pub_ukprn=None,
            tef_outcome="Gold",
        )

        result = build_institution_json_ld(
            institution,
            "https://example.com/",
        )

        self.assertNotIn("subjectOf", result)
        self.assertNotIn("additionalProperty", result)
