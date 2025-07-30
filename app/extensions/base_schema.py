from typing import Any

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True, use_enum_values=True, populate_by_name=True
    )

    def to_dict(self, **kwargs) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True, **kwargs)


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
