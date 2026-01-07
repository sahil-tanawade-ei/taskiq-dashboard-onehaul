from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.users.schemas.user_schema import UserReadSummary


class ValidateOrganizationUserUniquenessRequestDto(BaseSchema):
    organization_persona_id: int | None = None
    email: EmailStr


class ValidateOrganizationUserUniquenessResponseDto(BaseSchema):
    is_valid: bool
    message: str
    description: str | None = None
    existing_user: UserReadSummary | None = None
    # existing_organization_user: OrganizationUserReadSummary | None = None
    action: str | None = None
