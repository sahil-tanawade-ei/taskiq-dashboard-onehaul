from pydantic import EmailStr

from app.constants.enums.organization_enums import OrganizationUserState, WorkScope
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_user import BaseOrganizationUser
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.organization.schemas.create_organization import CreateOrganizationStakeholderRequestDto


class CreateOrganizationUserRequest(BaseSchema):
    organization_id: int
    organization_persona_id: int
    email: EmailStr
    alternate_email: EmailStr | None = None
    name: str
    primary_mobile_number: str
    primary_mobile_country_code: str
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    work_scope: WorkScope | None = None
    tags: list[str] | None = None
    stakeholder: CreateOrganizationStakeholderRequestDto


class CreateOrganizationUserResponse(BaseOrganizationUser):
    id: int
    state: OrganizationUserState
    user: UserReadSummary
