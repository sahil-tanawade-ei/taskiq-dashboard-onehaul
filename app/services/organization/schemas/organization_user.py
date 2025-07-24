
from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState

class BaseOrganizationUser(BaseSchema):
    organization_id: str
    organization_persona_id: str
    user_id: int

class CreateOrganizationModalUser(BaseOrganizationUser):
    state: OrganizationState = OrganizationState.ACTIVE.value

class ReadOrganizationModalUser(BaseOrganizationUser):
    id: int
    state: OrganizationState
