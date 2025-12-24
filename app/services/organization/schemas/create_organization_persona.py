from app.constants.enums.organization_enums import OrganizationPersonaType, OrganizationState
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_persona import BaseOrganizationPersona


class CreateOrganizationPersonaRequestDto(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class OrganizationPersonaCreate(BaseOrganizationPersona):
    tenant_entity_id: int | None = None
    business_name: str | None = None
    business_type: str | None = None
    state: OrganizationState = OrganizationState.ACTIVE
    display_id: str


class CreateOrganizationPersonaResponseDto(BaseSchema):
    id: int
    display_id: str
