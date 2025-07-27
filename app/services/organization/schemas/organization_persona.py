from typing import Optional

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState, OrganizationPersonaType


class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class OrganizationPersonaCreate(BaseOrganizationPersona):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationPersonaRead(BaseOrganizationPersona):
    id: int
    state: OrganizationState
