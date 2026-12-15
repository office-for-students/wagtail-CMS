from django.test import SimpleTestCase

from structured_data.builders.faq_builder import build_faq_json_ld


class BuildFaqJsonLdTests(SimpleTestCase):

    def setUp(self):
        self.page_url = "https://example.com/course/"
        self.questions = [
            {
                "question": "How long is the course?",
                "answer": "The course takes three years to complete.",
            },
            {
                "question": "Can I study abroad?",
                "answer": "Yes, an optional year abroad is available.",
            },
        ]

    def test_returns_faq_page(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        self.assertEqual(result["@type"], "FAQPage")

    def test_includes_correct_id(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        self.assertEqual(
            result["@id"],
            "https://example.com/course#faq",
        )

    def test_includes_page_url(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        self.assertEqual(result["url"], self.page_url)

    def test_includes_all_questions(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        self.assertEqual(len(result["mainEntity"]), 2)

    def test_question_has_correct_structure(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        first_question = result["mainEntity"][0]

        self.assertEqual(first_question["@type"], "Question")
        self.assertEqual(
            first_question["name"],
            "How long is the course?",
        )

    def test_answer_has_correct_structure(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        first_answer = result["mainEntity"][0]["acceptedAnswer"]

        self.assertEqual(first_answer["@type"], "Answer")
        self.assertEqual(
            first_answer["text"],
            "The course takes three years to complete.",
        )

    def test_uses_custom_faq_id(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
            faq_id="course-faq",
        )

        self.assertEqual(
            result["@id"],
            "https://example.com/course#course-faq",
        )

    def test_removes_trailing_slash_before_adding_id(self):
        result = build_faq_json_ld(
            page_url="https://example.com/course////",
            questions=self.questions,
        )

        self.assertEqual(
            result["@id"],
            "https://example.com/course#faq",
        )

    def test_preserves_original_page_url(self):
        url = "https://example.com/course/"

        result = build_faq_json_ld(
            page_url=url,
            questions=self.questions,
        )

        self.assertEqual(result["url"], url)

    def test_returns_none_when_questions_are_empty(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=[],
        )

        self.assertIsNone(result)

    def test_returns_none_when_questions_are_none(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=None,
        )

        self.assertIsNone(result)

    def test_raises_error_when_question_is_missing(self):
        questions = [
            {
                "answer": "The course takes three years to complete.",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_answer_is_missing(self):
        questions = [
            {
                "question": "How long is the course?",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_question_is_empty(self):
        questions = [
            {
                "question": "",
                "answer": "The course takes three years to complete.",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_answer_is_empty(self):
        questions = [
            {
                "question": "How long is the course?",
                "answer": "",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_question_contains_only_whitespace(self):
        questions = [
            {
                "question": "   ",
                "answer": "A valid answer.",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_answer_contains_only_whitespace(self):
        questions = [
            {
                "question": "A valid question?",
                "answer": "   ",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_question_item_is_not_a_dictionary(self):
        questions = [
            "Invalid FAQ item",
        ]

        with self.assertRaises(AttributeError):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_raises_error_when_question_is_none(self):
        questions = [
            {
                "question": None,
                "answer": "A valid answer.",
            },
        ]

        with self.assertRaisesMessage(
                ValueError,
                "FAQ items require a question and an answer.",
        ):
            build_faq_json_ld(
                page_url=self.page_url,
                questions=questions,
            )

    def test_preserves_all_faq_items_in_original_order(self):
        result = build_faq_json_ld(
            page_url=self.page_url,
            questions=self.questions,
        )

        self.assertEqual(
            [
                item["name"]
                for item in result["mainEntity"]
            ],
            [
                "How long is the course?",
                "Can I study abroad?",
            ],
        )
