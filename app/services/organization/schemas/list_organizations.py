from atexit import register
from datetime import datetime
from typing import Any

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary
from app.constants.enums.organization_enums import (
    OrganizationPersonaType,
    OrganizationKycState,
    OrganizationActivationState,
    OrganizationPersonaState,
    OrganizationBusinessType,
)


class AdditionOverlapFilter(BaseSchema):
    addition_start_date: str
    addition_end_date: str


class UpdatingOverlapFilter(BaseSchema):
    updating_start_date: str
    updating_end_date: str


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    organization_id: int | list[int] | None = None
    tenant_entity_id: int | list[int] | None = None
    persona_type: OrganizationPersonaType | list[OrganizationPersonaType] | None = None
    kyc_state: list[OrganizationKycState] | None = None
    activation_state: list[OrganizationActivationState] | None = None
    state: OrganizationPersonaState | list[OrganizationPersonaState] | None = None
    business_type: OrganizationBusinessType | None = None
    added_by_user_id: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    addition_overlap: AdditionOverlapFilter | None = None
    account_owner: int | None = None
    registered_country_id: int | None = None
    updating_overlap: UpdatingOverlapFilter | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationsRequestDto(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListOrganizationsResponseDto(BaseListResponseDto):
    data: list[OrganizationPersonaReadSummary] = []
