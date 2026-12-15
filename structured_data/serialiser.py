import json
from django.utils.safestring import mark_safe


def serialise_json_ld(data):
    """
    Serialise structured data into JSON
    """
    json_data = json.dumps(
        data,
        ensure_ascii=False,
        allow_nan=False,
    )

    json_data = (
        json_data
        .replace("<", "\\u003C")
        .replace(">", "\\u003E")
        .replace("&", "\\u0026")
    )

    return mark_safe(json_data)
