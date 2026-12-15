def build_faq_json_ld(page_url, questions, faq_id="faq"):
    """Build JSON-LD describing a frequently asked questions page."""

    if not questions:
        return None

    faq_items = []

    for item in questions:
        question = item.get("question")
        answer = item.get("answer")

        if not question or not answer:
            raise ValueError(
                "FAQ items require a question and an answer."
            )

        if not question or not str(question).strip():
            raise ValueError(
                "FAQ items require a question and an answer."
            )

        if not answer or not str(answer).strip():
            raise ValueError(
                "FAQ items require a question and an answer."
            )

        faq_items.append({
            "@type": "Question",
            "name": question,
            "acceptedAnswer": {
                "@type": "Answer",
                "text": answer,
            },
        })

    page_url_without_slash = page_url.rstrip("/")

    return {
        "@type": "FAQPage",
        "@id": f"{page_url_without_slash}#{faq_id}",
        "url": page_url,
        "mainEntity": faq_items,
    }
