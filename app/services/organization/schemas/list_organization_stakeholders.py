from app.constants.enums.organization_enums import (
    OrganizationStakeholderState,
    OrganizationStakeholderType,
)
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.organization.schemas.organization_stakeholder import (
    OrganizationStakeholderReadSummary,
)


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    stakeholder_type: OrganizationStakeholderType | list[OrganizationStakeholderType] | None = None
    state: OrganizationStakeholderState | list[OrganizationStakeholderState] | None = None
    stakeholder_id: int | list[int] | None = None
    organization_user_id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationStakeholdersRequestDto(BaseListRequestDto):
    organization_persona_id: int
    filters: AllFilterFields | None = None


class ListOrganizationStakeholdersResponseDto(BaseListResponseDto):
    data: list[OrganizationStakeholderReadSummary] = []

