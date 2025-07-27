from app.extensions.base_schema import BaseSchema


class CreateOrganizationUserRequest(BaseSchema):
    organization_id: int
    organization_persona_id: int
    user_id: int


class CreateOrganizationUserResponse(BaseSchema):
    id: int
    organization_id: int
