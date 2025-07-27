from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_schema import BaseSchema


class CreateOrganizationPersonaRequestDto(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class CreateOrganizationPersonaResponseDto(BaseSchema):
    id: int
