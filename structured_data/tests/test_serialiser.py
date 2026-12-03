import json

from structured_data.serialiser import serialise_json_ld


def test_serialise_json_ld_returns_valid_json():
    data = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": "Cwrs cyfrifiadura",
    }

    result = serialise_json_ld(data)

    parsed_result = json.loads(result)

    assert parsed_result == data


def test_serialise_json_ld_escapes_html_sensitive_characters():
    data = {
        "@type": "Course",
        "name": "Course <script> & testing",
    }

    result = serialise_json_ld(data)

    assert "<script>" not in result
    assert "&" not in result

    assert json.loads(result)["name"] == "Course <script> & testing"
