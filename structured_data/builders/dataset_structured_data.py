def build_dataset_json_ld(
        page_url,
        name,
        description=None,
        dataset_id="dataset",
        about_id=None,
        variables_measured=None,
        temporal_coverage=None,
):
    """
    Build JSON-LD describing a dataset.
    """

    page_url_without_slash = page_url.rstrip("/")

    dataset = {
        "@type": "Dataset",
        "@id": f"{page_url_without_slash}#{dataset_id}",
        "url": page_url,
        "name": name,
        "isPartOf": {
            "@id": f"{page_url_without_slash}#webpage",
        },
    }

    if description:
        dataset["description"] = description

    if about_id:
        dataset["about"] = {
            "@id": about_id,
        }

    if variables_measured:
        dataset["variableMeasured"] = variables_measured

    if temporal_coverage:
        dataset["temporalCoverage"] = str(temporal_coverage)

    return dataset
