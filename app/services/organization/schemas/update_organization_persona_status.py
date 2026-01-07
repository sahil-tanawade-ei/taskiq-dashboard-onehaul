from app.constants.enums.organization_enums import OrganizationPersonaState
from app.extensions.base_schema import BaseSchema


class UpdateOrganizationPersonaStateRequestDto(BaseSchema):
    organization_persona_id: int
    state: OrganizationPersonaState


class UpdateOrganizationPersonaStateResponseDto(BaseSchema):
    id: int
    state: str
    message: str

