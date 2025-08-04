
from app.constants.enums.organization_enums import OrganizationPersonaType, OrganizationState
from app.extensions.base_schema import BaseSchema


class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class OrganizationPersonaCreate(BaseOrganizationPersona):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationPersonaRead(BaseOrganizationPersona):
    id: int
    state: OrganizationState
