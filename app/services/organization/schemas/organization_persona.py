from typing import Optional

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState, PersonaType


class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: PersonaType | None = None


class OrganizationPersonaCreate(BaseOrganizationPersona):
    state: OrganizationState = OrganizationState.ACTIVE.value

class OrganizationPersonaRead(BaseOrganizationPersona):
    id: int
    state: OrganizationState
