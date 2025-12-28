from pydantic import EmailStr

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationUserState
from app.services.users.schemas.user_schema import UserReadSummary


class CreateOrganizationUserRequest(BaseSchema):
    organization_id: int
    organization_persona_id: int
    email: EmailStr
    name: str
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    work_scope: str | None = None
    tags: list[str] | None = None


class CreateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: OrganizationUserState
    user: UserReadSummary

