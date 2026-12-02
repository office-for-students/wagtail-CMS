from structured_data.builders.breadcrumb_structured_data import (
    build_breadcrumb_json_ld,
)


def build_page_json_ld(
        *,
        page_url,
        main_entity,
        page_title=None,
        page_language=None,
        entities=None,
        mentions=None,
        breadcrumb_items=None,
):
    """
    Build a generic Schema.org WebPage graph.
    """

    if not isinstance(main_entity, dict):
        raise TypeError("main_entity must be a dictionary.")

    main_entity_id = main_entity.get("@id")

    if not main_entity_id:
        raise ValueError("The main entity must contain an @id.")

    webpage = {
        "@type": "WebPage",
        "@id": f"{page_url.rstrip('/')}#webpage",
        "url": page_url,
        "name": page_title or main_entity.get("name", ""),
        "mainEntity": {
            "@id": main_entity_id,
        },
    }

    if mentions:
        webpage["mentions"] = mentions

    if page_language:
        webpage["inLanguage"] = page_language

    graph = [main_entity]
    graph.extend(entities or [])

    if breadcrumb_items:
        breadcrumb = build_breadcrumb_json_ld(
            breadcrumb_items,
            f"{page_url.rstrip('/')}#breadcrumb",
        )

        if breadcrumb:
            webpage["breadcrumb"] = {
                "@id": breadcrumb["@id"],
            }
            graph.append(breadcrumb)

    graph.append(webpage)

    _validate_graph(graph)

    return {
        "@context": "https://schema.org",
        "@graph": graph,
    }


def _validate_graph(graph):
    """Check that entity IDs are unique within this graph."""

    identifiers = [
        entity["@id"]
        for entity in graph
        if entity.get("@id")
    ]

    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Duplicate entity @id found in JSON-LD graph.")
