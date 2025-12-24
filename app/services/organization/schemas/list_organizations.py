from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary
from app.constants.enums.organization_enums import OrganizationPersonaType, OrganizationKycState, OrganizationActivationState


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    organization_id: int | list[int] | None = None
    tenant_entity_id: int | list[int] | None = None
    persona_type: OrganizationPersonaType | list[OrganizationPersonaType] | None = None
    kyc_state: OrganizationKycState | list[OrganizationKycState] | None = None
    activation_state: OrganizationActivationState | list[OrganizationActivationState] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationsRequestDto(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListOrganizationsResponseDto(BaseListResponseDto):
    data: list[OrganizationPersonaReadSummary] = []


