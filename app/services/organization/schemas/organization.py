from app.constants.enums.organization_enums import OrganizationState
from app.extensions.base_schema import BaseSchema


class BaseOrganization(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int


class OrganizationCreate(BaseOrganization):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationRead(BaseOrganization):
    id: int
    state: OrganizationState

class OrganizationReadSummary(BaseSchema):
    id: int
    legal_name: str
    trade_name: str
