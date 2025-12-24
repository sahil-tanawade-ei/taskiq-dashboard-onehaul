from app.extensions.base_schema import BaseSchema


class DiscontinueOrganizationPersonaRequestDto(BaseSchema):
    organization_persona_id: int


class DiscontinueOrganizationPersonaResponseDto(BaseSchema):
    id: int
    organization_persona_id: int
    state: str
    message: str

