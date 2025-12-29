from app.extensions.base_schema import BaseSchema


class DeactivateOrganizationUserRequest(BaseSchema):
    organization_user_id: int


class DeactivateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: str

