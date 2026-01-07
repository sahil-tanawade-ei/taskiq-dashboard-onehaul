from app.extensions.base_schema import BaseSchema


class ReactivateOrganizationUserRequest(BaseSchema):
    organization_user_id: int


class ReactivateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user_id: int
    state: str

