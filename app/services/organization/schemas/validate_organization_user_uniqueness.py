from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary

class ValidateOrganizationUserUniquenessRequestDto(BaseSchema):
    organization_id: int | None = None
    organization_persona_id: int | None = None
    email: EmailStr


class ValidateOrganizationUserUniquenessResponseDto(BaseSchema):
    is_valid: bool
    message: str
    existing_user: UserReadSummary | None = None
    action: str | None = None
    # existing_organization_user: OrganizationUserReadSummary | None = None
