from structured_data.builders.breadcrumb_builder import (
    build_breadcrumb_json_ld,
)


def build_page_json_ld(
        *,
        page_url,
        main_entity,
        page_type="WebPage",
        page_title=None,
        page_language=None,
        entities=None,
        mentions=None,
        breadcrumb_items=None,
):
    """
    Build a generic Schema.org page graph.
    """

    if not isinstance(main_entity, dict):
        raise TypeError("main_entity must be a dictionary.")

    main_entity_id = main_entity.get("@id")

    if not main_entity_id:
        raise ValueError("The main entity must contain an @id.")

    page = {
        "@type": page_type,
        "@id": f"{page_url.rstrip('/')}#{page_type}",
        "url": page_url,
        "name": page_title or main_entity.get("name", ""),
        "mainEntity": {
            "@id": main_entity_id,
        },
    }

    if mentions:
        page["mentions"] = mentions

    if page_language:
        page["inLanguage"] = page_language

    graph = [main_entity]
    graph.extend(entities or [])

    if breadcrumb_items:
        breadcrumb = build_breadcrumb_json_ld(
            breadcrumb_items,
            f"{page_url.rstrip('/')}#breadcrumb",
        )

        if breadcrumb:
            page["breadcrumb"] = {
                "@id": breadcrumb["@id"],
            }
            graph.append(breadcrumb)

    graph.append(page)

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
