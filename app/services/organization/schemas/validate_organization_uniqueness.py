from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary


class ValidateOrganizationUniquenessRequestDto(BaseSchema):
    tax_number: str
    country_id: int
    persona_type: OrganizationPersonaType


class ValidateOrganizationUniquenessResponseDto(BaseSchema):
    is_valid: bool
    message: str | None = None
    description: str | None = None
    existing_organization: OrganizationReadSummary | None = None
    # existing_organization_persona: OrganizationPersonaReadSummary | None = None
    existing_organization_user: OrganizationUserReadSummary | None = None
    action: str | None = None

