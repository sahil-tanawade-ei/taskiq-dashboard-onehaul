from app.constants.enums.organization_enums import OrganizationStakeholderMappedTo, OrganizationStakeholderState, OrganizationStakeholderType
from app.extensions.base_schema import BaseSchema


class BaseOrganizationStakeholderCreate(BaseSchema):
    organization_persona_id: int
    organization_user_id: int | None = None
    mapped_to: OrganizationStakeholderMappedTo
    stakeholder_id: int
    stakeholder_type: OrganizationStakeholderType
    functional_mapping_id: int
    service_type: str
    state: str = OrganizationStakeholderState.ACTIVE.value
    is_default: bool = True


class CreateOrganizationStakeholderRequestDto(BaseOrganizationStakeholderCreate):
    pass


class OrganizationStakeholderCreate(BaseOrganizationStakeholderCreate):
    pass


class CreateOrganizationStakeholderResponseDto(BaseSchema):
    id: int
    organization_persona_id: int
    organization_user_id: int | None
    mapped_to: str
    stakeholder_id: int
    stakeholder_type: str
    stakeholder_rm_ids: list[int] | None
    functional_mapping_id: int | None
    service_type: str | None
    state: str

