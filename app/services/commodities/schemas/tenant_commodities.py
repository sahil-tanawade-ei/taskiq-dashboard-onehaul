from utility_app.constants.enums.commodity_enums import CommodityGroupServicesMapped

from app.constants.enums.commodity_enums import TenantCommodityState
from app.extensions.base_schema import BaseSchema


class BaseTenantCommodity(BaseSchema):
    section: str | None = None
    chapter: str | None = None
    heading: str | None = None
    code: str
    is_potential_dg: bool | None = None
    sub_heading: str | None = None
    description: str | None = None
    un_number: str | None = None
    na_number: str | None = None
    dg_class: str | None = None
    dg_subclass: str | None = None
    packing_type: str | None = None
    code_type: str
    code_source: str
    cargo_type: str | None = None
    utility_commodity_id: int | list[int] | None = None
    level: int | None = None
    tags: list[str] | None = None


class TenantCommodityCreate(BaseTenantCommodity):
    id: int | None = None
    state: TenantCommodityState = TenantCommodityState.ACTIVE
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    utility_commodity_id: int | None = None
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None


class TenantCommodityRead(BaseTenantCommodity):
    id: int
    state: TenantCommodityState


class TenantCommodityReadSummary(BaseSchema):
    id: int
    section: str | None = None
    chapter: str | None = None
    heading: str | None = None
    sub_heading: str | None = None
    code: str
    description: str | None = None
    code_type: str | None = None
