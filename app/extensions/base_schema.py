from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic_core.core_schema import ValidationInfo


class BaseSchema(BaseModel):
    _ctx: dict | None = None

    model_config = ConfigDict(
        from_attributes=True, use_enum_values=True, populate_by_name=True
    )

    def to_dict(self, mode: str = "json", **kwargs) -> dict[str, Any]:
        data = self.model_dump(mode=mode, exclude_none=True, **kwargs)

        if mode == "python":
            for k, v in data.items():
                if isinstance(v, Enum):
                    data[k] = v.value
        return data

    @classmethod
    def shape(cls) -> dict[str, Any]:
        schema = cls.model_json_schema()
        defs = schema.get("$defs", {})

        def resolve_ref(ref: str) -> dict[str, Any]:
            ref_name = ref.split("/")[-1]
            return defs.get(ref_name, {})

        def extract(node: dict[str, Any]) -> Any:
            if "$ref" in node:
                return extract(resolve_ref(node["$ref"]))

            if "allOf" in node:
                for item in node["allOf"]:
                    return extract(item)

            node_type = node.get("type")

            if node_type == "object":
                return {
                    key: extract(value)
                    for key, value in node.get("properties", {}).items()
                }

            if node_type == "array":
                items = node.get("items", {})
                return [extract(items)]

            return None

        return extract({"type": "object", "properties": schema.get("properties", {})})

    @model_validator(mode="after")
    def store_context(self, info: ValidationInfo):
        self._ctx = info.context or {}
        return self


class BaseListRequestDto(BaseSchema):
    filters: dict[str, Any] | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class BaseListResponseDto(BaseSchema):
    data: list[dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int
