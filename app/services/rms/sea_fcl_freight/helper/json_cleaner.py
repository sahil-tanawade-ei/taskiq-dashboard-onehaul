import ast
import json
from typing import Any

import pandas as pd

from app.utils.json_helper import deep_parse_json


class JsonCleaner:
    def __init__(self):
        pass

    @staticmethod
    def _prepare_row(row) -> dict:
        if hasattr(row, "to_dict"):
            row = row.to_dict()

        empty_tokens = {"", "null", "[]", "{}", "na", "n/a", "none", "nil", "nullptr"}

        for k, v in list(row.items()):
            if isinstance(v, str) and v.strip().lower() in empty_tokens:
                row[k] = None
                continue
            if pd.isna(v):
                row[k] = None
                continue

        try:
            parsed = deep_parse_json(row)
        except Exception:
            parsed = row

        parsed = JsonCleaner._deep_parse_json_safe(parsed)

        return parsed

    @staticmethod
    def _deep_parse_json_safe(obj: Any, _seen: set | None = None) -> Any:
        if _seen is None:
            _seen = set()
        obj_id = id(obj)
        if obj_id in _seen:
            return obj
        _seen.add(obj_id)

        if isinstance(obj, str):
            s = obj.strip()
            if not s:
                return obj
            try:
                parsed = json.loads(s)
            except Exception:
                try:
                    parsed = ast.literal_eval(s)
                except Exception:
                    return obj
            return JsonCleaner._deep_parse_json_safe(parsed, _seen)

        if isinstance(obj, dict):
            return {k: JsonCleaner._deep_parse_json_safe(v, _seen) for k, v in obj.items()}

        if isinstance(obj, (list, tuple, set)):
            container_type = type(obj)
            parsed_list = [JsonCleaner._deep_parse_json_safe(v, _seen) for v in obj]
            return container_type(parsed_list)

        return obj
