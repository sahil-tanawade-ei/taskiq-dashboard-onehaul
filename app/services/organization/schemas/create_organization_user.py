from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationUserState


class CreateOrganizationUserRequest(BaseSchema):
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: str = OrganizationUserState.ACTIVE.value


class CreateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: str
