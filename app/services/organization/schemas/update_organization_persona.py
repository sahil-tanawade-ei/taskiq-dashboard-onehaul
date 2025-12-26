from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_persona import OrganizationPersonaRead


class UpdateOrganizationPersonaRequestDto(BaseSchema):
    id: int
    business_name: str | None = None
    business_type: str | None = None


class UpdateOrganizationPersonaResponseDto(BaseSchema):
    organization_persona: OrganizationPersonaRead

