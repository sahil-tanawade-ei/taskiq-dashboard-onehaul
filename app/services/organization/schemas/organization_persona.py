from typing import Optional

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState, PersonaType


class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: PersonaType | None = None


class CreateOrganizationPersonaModal(BaseOrganizationPersona):
    state: OrganizationState = OrganizationState.ACTIVE.value

class ReadOrganizationPersonaModal(BaseOrganizationPersona):
    id: int
    state: OrganizationState
