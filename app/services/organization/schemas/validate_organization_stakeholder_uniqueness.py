from app.constants.enums.organization_enums import OrganizationStakeholderType
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderReadSummary


class ValidateOrganizationStakeholderUniquenessRequestDto(BaseSchema):
    organization_persona_id: int
    stakeholder_type: OrganizationStakeholderType
    organization_user_id: int | None = None
    service_type: str


class ValidateOrganizationStakeholderUniquenessResponseDto(BaseSchema):
    is_valid: bool
    message: str
    description: str | None = None
    existing_stakeholder: OrganizationStakeholderReadSummary | None = None

