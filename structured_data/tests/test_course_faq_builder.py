from unittest.mock import (
    patch,
    MagicMock,
)

from django.test import SimpleTestCase

from structured_data.builders.course_faq_builder import (
    get_course_section_answer,
    build_course_faqs,
)


class GetCourseSectionAnswerTests(SimpleTestCase):

    def setUp(self):
        self.course = MagicMock()
        self.accordion = MagicMock()

        self.accordion.value = MagicMock()
        self.accordion.value.data_set.return_value = "overview"

        self.context = {
            "request_context": "example",
        }

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_returns_plain_text_from_rendered_html(
            self,
            mock_render,
    ):
        mock_render.return_value = (
            "<p>This is a course overview.</p>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(
            result,
            "This is a course overview.",
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_uses_correct_template_name(self, mock_render):
        mock_render.return_value = "<p>Overview</p>"

        get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        mock_render.assert_called_once_with(
            "courses/new_course_details/partials/overview_body.html",
            {
                **self.context,
                "course_details": self.course,
                "block": self.accordion,
            },
            request=None,
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_passes_request_to_template_renderer(
            self,
            mock_render,
    ):
        request = MagicMock()
        mock_render.return_value = "<p>Overview</p>"

        get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
            request=request,
        )

        self.assertEqual(
            mock_render.call_args.kwargs["request"],
            request,
        )

    def test_returns_none_when_dataset_is_missing(self):
        self.accordion.value.data_set.return_value = None

        with patch(
                "structured_data.builders.course_faq_builder.render_to_string"
        ) as mock_render:
            result = get_course_section_answer(
                course=self.course,
                accordion=self.accordion,
                context=self.context,
            )

        self.assertIsNone(result)
        mock_render.assert_not_called()

    def test_returns_none_when_dataset_is_empty(self):
        self.accordion.value.data_set.return_value = ""

        with patch(
                "structured_data.builders.course_faq_builder.render_to_string"
        ) as mock_render:
            result = get_course_section_answer(
                course=self.course,
                accordion=self.accordion,
                context=self.context,
            )

        self.assertIsNone(result)
        mock_render.assert_not_called()

    def test_returns_none_when_dataset_contains_invalid_characters(
            self,
    ):
        self.accordion.value.data_set.return_value = "../overview"

        with patch(
                "structured_data.builders.course_faq_builder.render_to_string"
        ) as mock_render:
            result = get_course_section_answer(
                course=self.course,
                accordion=self.accordion,
                context=self.context,
            )

        self.assertIsNone(result)
        mock_render.assert_not_called()

    def test_returns_none_when_dataset_contains_spaces(self):
        self.accordion.value.data_set.return_value = "course overview"

        with patch(
                "structured_data.builders.course_faq_builder.render_to_string"
        ) as mock_render:
            result = get_course_section_answer(
                course=self.course,
                accordion=self.accordion,
                context=self.context,
            )

        self.assertIsNone(result)
        mock_render.assert_not_called()

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_removes_script_tags_and_content(self, mock_render):
        mock_render.return_value = (
            "<p>Course overview</p>"
            "<script>alert('test')</script>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(result, "Course overview")
        self.assertNotIn("alert", result)

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_removes_style_tags_and_content(self, mock_render):
        mock_render.return_value = (
            "<style>.hidden { display: none; }</style>"
            "<p>Course overview</p>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(result, "Course overview")
        self.assertNotIn("display", result)

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_strips_html_tags(self, mock_render):
        mock_render.return_value = (
            "<div><h2>Overview</h2>"
            "<p>Course information</p></div>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(
            result,
            "Overview Course information",
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_decodes_html_entities(self, mock_render):
        mock_render.return_value = (
            "<p>Research &amp; Development</p>"
            "<p>Study &lt;advanced&gt; topics.</p>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(
            result,
            "Research & Development Study <advanced> topics.",
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_normalises_whitespace(self, mock_render):
        mock_render.return_value = (
            "<p>  Course    overview </p>"
            "<div>   Additional information   </div>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(
            result,
            "Course overview Additional information",
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_preserves_text_from_list_items(self, mock_render):
        mock_render.return_value = (
            "<ul>"
            "<li>First requirement</li>"
            "<li>Second requirement</li>"
            "</ul>"
        )

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertEqual(
            result,
            "First requirement Second requirement",
        )

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_returns_none_when_rendered_html_contains_no_text(
            self,
            mock_render,
    ):
        mock_render.return_value = "<div></div>"

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertIsNone(result)

    @patch(
        "structured_data.builders.course_faq_builder.render_to_string"
    )
    def test_returns_none_when_rendered_html_contains_only_whitespace(
            self,
            mock_render,
    ):
        mock_render.return_value = "<p>   </p>"

        result = get_course_section_answer(
            course=self.course,
            accordion=self.accordion,
            context=self.context,
        )

        self.assertIsNone(result)


class BuildCourseFaqsTests(SimpleTestCase):

    def setUp(self):
        self.course = MagicMock()
        self.page = MagicMock()
        self.context = {"example": "context"}

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_builds_faq_from_valid_accordion(
            self,
            mock_get_answer,
    ):
        accordion = MagicMock()
        accordion.value.get.return_value = "Course overview"

        self.page.accordions = [accordion]

        mock_get_answer.return_value = (
            "This course provides an introduction."
        )

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(
            result,
            [
                {
                    "question": "Course overview",
                    "answer": (
                        "This course provides an introduction."
                    ),
                },
            ],
        )

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_skips_accordion_without_heading(
            self,
            mock_get_answer,
    ):
        accordion = MagicMock()
        accordion.value.get.return_value = ""

        self.page.accordions = [accordion]

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(result, [])
        mock_get_answer.assert_not_called()

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_skips_accordion_when_answer_is_none(
            self,
            mock_get_answer,
    ):
        accordion = MagicMock()
        accordion.value.get.return_value = "Course overview"

        self.page.accordions = [accordion]

        mock_get_answer.return_value = None

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(result, [])

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_builds_multiple_faqs_in_original_order(
            self,
            mock_get_answer,
    ):
        headings = [
            "Course overview",
            "Entry requirements",
            "Career opportunities",
        ]

        accordions = []

        for heading in headings:
            accordion = MagicMock()
            accordion.value.get.return_value = heading
            accordions.append(accordion)

        self.page.accordions = accordions

        mock_get_answer.side_effect = [
            "Overview answer",
            "Requirements answer",
            "Career answer",
        ]

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(
            result,
            [
                {
                    "question": "Course overview",
                    "answer": "Overview answer",
                },
                {
                    "question": "Entry requirements",
                    "answer": "Requirements answer",
                },
                {
                    "question": "Career opportunities",
                    "answer": "Career answer",
                },
            ],
        )

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_passes_course_context_and_request_to_answer_builder(
            self,
            mock_get_answer,
    ):
        accordion = MagicMock()
        accordion.value.get.return_value = "Course overview"

        self.page.accordions = [accordion]

        request = MagicMock()
        mock_get_answer.return_value = "Course answer"

        build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
            request=request,
        )

        mock_get_answer.assert_called_once_with(
            course=self.course,
            accordion=accordion,
            context=self.context,
            request=request,
        )

    def test_returns_empty_list_when_page_has_no_accordions(self):
        self.page.accordions = []

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(result, [])

    @patch(
        "structured_data.builders.course_faq_builder.get_course_section_answer"
    )
    def test_skips_entries_without_heading_and_continues_processing(
            self,
            mock_get_answer,
    ):
        invalid_accordion = MagicMock()
        invalid_accordion.value.get.return_value = ""

        valid_accordion = MagicMock()
        valid_accordion.value.get.return_value = "Entry requirements"

        self.page.accordions = [
            invalid_accordion,
            valid_accordion,
        ]

        mock_get_answer.return_value = "A-level requirements apply."

        result = build_course_faqs(
            course=self.course,
            page=self.page,
            context=self.context,
        )

        self.assertEqual(
            result,
            [
                {
                    "question": "Entry requirements",
                    "answer": "A-level requirements apply.",
                },
            ],
        )

        mock_get_answer.assert_called_once()
