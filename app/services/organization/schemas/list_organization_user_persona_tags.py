from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.organization.schemas.organization_user_persona_tag import OrganizationUserPersonaTagReadSummary


class ListOrganizationUserPersonaTagsRequestDto(BaseListRequestDto):
    tenant_entity_id: int
    persona_type: OrganizationPersonaType


class ListOrganizationUserPersonaTagsResponseDto(BaseListResponseDto):
    data: list[OrganizationUserPersonaTagReadSummary]

