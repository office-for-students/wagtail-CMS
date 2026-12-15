import re
from html import unescape

from django.template.loader import render_to_string
from django.utils.html import strip_tags


def get_course_section_answer(
        course,
        accordion,
        context,
        request=None,
):
    block = accordion.value
    data_set = block.data_set()

    if not data_set or not re.fullmatch(
            r"[a-zA-Z0-9_-]+",
            str(data_set),
    ):
        return None

    template_name = (
        "courses/new_course_details/partials/"
        f"{data_set}_body.html"
    )

    partial_context = {
        **context,
        "course_details": course,
        "block": accordion,
    }

    html = render_to_string(
        template_name,
        partial_context,
        request=request,
    )

    # Remove scripts and styles.
    html = re.sub(
        r"<(script|style)\b[^>]*>.*?</\1>",
        "",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    # Preserve boundaries between common HTML elements.
    html = re.sub(
        r"</(p|div|li|h[1-6]|tr)>|<br\s*/?>",
        " ",
        html,
        flags=re.IGNORECASE,
    )

    answer = unescape(strip_tags(html))
    answer = " ".join(answer.split())

    return answer or None


def build_course_faqs(course, page, context, request=None):
    questions = []

    for accordion in page.accordions:
        block = accordion.value
        heading = block.get("heading")

        if not heading:
            continue

        answer = get_course_section_answer(
            course=course,
            accordion=accordion,
            context=context,
            request=request,
        )

        if answer is None:
            continue

        questions.append({
            "question": heading,
            "answer": answer,
        })

    return questions
