import json


def deep_parse_json(row: dict) -> dict:
    def try_parse(value: str):
        if not isinstance(value, str):
            return value
        value = value.strip()
        if not value:
            return value
        try:
            parsed = json.loads(value)
            return deep_parse(parsed)
        except (json.JSONDecodeError, TypeError):
            return value

    def deep_parse(obj):
        if isinstance(obj, dict):
            return {k: try_parse(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [try_parse(v) for v in obj]
        return obj

    return {k: try_parse(v) for k, v in row.items()}
