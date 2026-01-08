from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationPersonaState


class GetOrganizationPersonaNavigationRequestDto(BaseSchema):
    organization_persona_id: int
    state: OrganizationPersonaState

class GetOrganizationPersonaNavigationResponseDto(BaseSchema):
    next_id: int | None = None
    prev_id: int | None = None
    total_count: int
