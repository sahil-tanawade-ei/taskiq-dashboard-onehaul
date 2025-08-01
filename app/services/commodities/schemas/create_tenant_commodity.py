from app.extensions.base_schema import BaseSchema


class CreateTenantCommodityRequest(BaseSchema):
    section: str | None = None
    chapter: str | None = None
    heading: str | None = None
    sub_heading: str | None = None
    code: str
    description: str | None = None
    is_potential_dg: bool
    un_number: str | None = None
    na_number: str | None = None
    dg_class: str | None = None
    dg_subclass: str | None = None
    packing_type: str | None = None
    utility_commodity_id: int | None = None


class CreateTenantCommodityResponse(BaseSchema):
    id: int
