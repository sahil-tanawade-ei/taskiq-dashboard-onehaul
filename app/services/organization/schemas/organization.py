
from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState

class BaseOrganization(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int

class CreateOrganizationModal(BaseOrganization):
    state: OrganizationState = OrganizationState.ACTIVE.value

class ReadOrganizationModal(BaseOrganization):
    id: int
    state: OrganizationState
