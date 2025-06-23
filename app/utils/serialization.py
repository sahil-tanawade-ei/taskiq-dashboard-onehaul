from enum import Enum


# Convert dict with enum to JSON-serializable dict
def serialize_dict_with_enums(data_dict):
    result = {}
    for key, value in data_dict.items():
        if isinstance(value, Enum):
            result[key] = value.value
        else:
            result[key] = value
    return result
