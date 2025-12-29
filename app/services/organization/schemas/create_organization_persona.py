from app.constants.enums.organization_enums import OrganizationPersonaType, OrganizationState
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_persona import BaseOrganizationPersona
from app.constants.enums.organization_enums import OrganizationKycState, OrganizationActivationState


class CreateOrganizationPersonaRequestDto(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class OrganizationPersonaCreate(BaseOrganizationPersona):
    tenant_entity_id: int
    business_name: str | None = None
    business_type: str | None = None
    state: OrganizationState = OrganizationState.ACTIVE
    display_id: str
    kyc_state: OrganizationKycState = OrganizationKycState.PENDING.value
    activation_state: OrganizationActivationState = OrganizationActivationState.PENDING.value
    added_by_user_id: int


class CreateOrganizationPersonaResponseDto(BaseSchema):
    id: int
    display_id: str
    kyc_state: OrganizationKycState
    activation_state: OrganizationActivationState
    state: OrganizationState
