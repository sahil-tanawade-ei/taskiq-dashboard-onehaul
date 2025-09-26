from app.constants.enums.tenant_enums import TenantEntityState
from app.extensions.base_schema import BaseSchema
from app.services.locations.schemas.tenant_location import TenantLocationRead
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchRead, TenantEntityBranchWithProductUnits
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingRead
from pydantic import computed_field, Field


class BaseTenantEntity(BaseSchema):
    tenant_id: int
    legal_name: str
    short_name: str
    is_primary: bool = False
    country_id: int | None = None
    country_of_registration: str | None = None



class TenantEntityCreate(BaseTenantEntity):
    tenant_id: int | None = None
    state: TenantEntityState = TenantEntityState.ACTIVE


class TenantEntityRead(BaseTenantEntity):
    id: int
    state: TenantEntityState | None = None


class TenantEntityReadSummary(BaseSchema):
    id: int
    legal_name: str
    short_name: str


class TenantEntityOnboard(BaseSchema):
    tenant_id: int | None = None
    legal_name: str | None = None
    short_name: str | None = None
    is_primary: bool = True
    country_of_registration: str | None = None


class TenantEntityUpdate(BaseSchema):
    id: int
    legal_name: str | None = None
    short_name: str | None = None
    is_primary: bool | None = None
    state: TenantEntityState | None = None
    country_of_registration: str | None = None


class TenantEntityWithBranches(TenantEntityRead):
    legal_name: str = Field(..., alias='name')
    branches: list[TenantEntityBranchWithProductUnits]
    country: TenantLocationRead | None = None
    product_seat_mappings: list[TenantProductSeatMappingRead] | None = None
    functional_mappings_count: int | None = 0
    product_seat_mappings_count: int = 0
