from app.extensions.base_schema import BaseSchema
from app.constants.enums.tenant_enums import TenantState


class BaseTenantEntityBranch(BaseSchema):
    tenant_id: int
    tenant_entity_id: int
    name: str
    nickname: str | None = None
    country_id: int | None = None
    is_auto_created: bool = False


class TenantEntityBranchCreate(BaseTenantEntityBranch):
    pass


class TenantEntityBranchRead(BaseTenantEntityBranch):
    id: int
    state: TenantState | None = None
    # Add any relationship fields here if needed
    # tenant_entity: TenantEntityReadSummary | None = None
    # country: TenantLocationReadSummary | None = None


class TenantEntityBranchUpdate(BaseSchema):
    id: int
    name: str | None = None
    nickname: str | None = None
    country_id: int | None = None
    state: TenantState | None = None
    is_auto_created: bool | None = None


class TenantEntityBranchReadSummary(BaseSchema):
    id: int
    name: str
    nickname: str | None = None
    state: TenantState | None = None
    is_auto_created: bool = False


class OnboardTenantEntityBranch(BaseSchema):
    name: str
    nickname: str | None = None
    country_id: int | None = None
    state: TenantState = TenantState.ACTIVE
    is_auto_created: bool = False
