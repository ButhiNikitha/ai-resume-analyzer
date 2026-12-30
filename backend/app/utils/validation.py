from flask import abort, request


def payload():
    data = request.get_json()
    if not isinstance(data, dict):
        abort(400, "Expected a JSON object.")
    return data


def field(data, key, limit=500, required=False):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > limit or "\x00" in value:
        abort(400, f"Invalid {key}.")
    if required and not value.strip():
        abort(400, f"Enter {key}.")
    return value.strip()
