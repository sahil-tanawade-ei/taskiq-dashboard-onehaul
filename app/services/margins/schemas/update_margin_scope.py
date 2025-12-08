from app.extensions.base_schema import BaseSchema


class UpdateMarginScopeRequest(BaseSchema):
    id: int
    rate_type: str | None = None
    rate_owning_tenant_entity_ids: list[int] | None = None


class UpdateMarginScopeResponse(BaseSchema):
    id: int
    message: str

