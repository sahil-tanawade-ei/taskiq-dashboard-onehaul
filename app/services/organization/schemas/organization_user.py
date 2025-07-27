from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState


class BaseOrganizationUser(BaseSchema):
    organization_id: int
    organization_persona_id: int
    user_id: int


class OrganizationUserCreate(BaseOrganizationUser):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationUserRead(BaseOrganizationUser):
    id: int
    state: OrganizationState
