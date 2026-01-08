from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationPersonaState
from app.services.organization.schemas.list_organization_personas import AllFilterFields


class FetchOrganizationPersonaNavigationRequestDto(BaseSchema):
    organization_persona_id: int
    state: OrganizationPersonaState
    sort_by: str = "created_at"
    sort_order: str = "desc"
    filters: AllFilterFields | None = None


class FetchOrganizationPersonaNavigationResponseDto(BaseSchema):
    next_id: int | None = None
    prev_id: int | None = None
    index: int
    size: int

