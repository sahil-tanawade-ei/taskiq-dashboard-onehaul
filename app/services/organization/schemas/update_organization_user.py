from pydantic import EmailStr

from app.constants.enums.organization_enums import WorkScope
from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.user_schema import UserReadSummary


class UpdateOrganizationUserRequest(BaseSchema):
    organization_user_id: int
    # User fields
    name: str | None = None
    email: EmailStr | None = None
    alternate_email: EmailStr | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    # OrganizationUser fields
    work_scope: WorkScope | None = None
    tags: list[str] | None = None


class UpdateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: str

