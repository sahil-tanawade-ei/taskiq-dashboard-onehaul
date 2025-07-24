from typing import Optional

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState

class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: Optional[str] = None


class CreateOrganizationPersonaModal(BaseOrganizationPersona):
    state: OrganizationState = OrganizationState.ACTIVE.value

class ReadOrganizationPersonaModal(BaseOrganizationPersona):
    id: int
    state: OrganizationState
