from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState
from app.services.users.schemas.user_schema import UserRead


class BaseOrganizationUser(BaseSchema):
    organization_id: int
    organization_persona_id: int
    user_id: int


class OrganizationUserCreate(BaseOrganizationUser):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationUserRead(BaseOrganizationUser):
    id: int
    state: OrganizationState


class OrganizationUserWithUserRead(BaseSchema):
    id: int
    organization_id: int
    user: UserRead
