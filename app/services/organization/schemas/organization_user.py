from typing import Any

from pydantic import model_serializer

from app.constants.enums.organization_enums import OrganizationState, OrganizationUserState, WorkScope
from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.user_schema import UserRead, UserReadSummary


class BaseOrganizationUser(BaseSchema):
    organization_id: int
    organization_persona_id: int
    user_id: int
    work_scope: WorkScope | None = None
    tags: list[str] | None = None


class OrganizationUserCreate(BaseOrganizationUser):
    state: OrganizationState = OrganizationState.ACTIVE


class OrganizationUserRead(BaseOrganizationUser):
    id: int
    state: OrganizationState


class OrganizationUserWithUserRead(BaseSchema):
    id: int
    organization_id: int
    organization_persona_id: int
    user: UserRead
    tags: list[str] | None = None
    work_scope: WorkScope | None = None
    state: OrganizationUserState

    @model_serializer
    def flatten_user(self) -> dict[str, Any]:
        base = {k: v for k, v in vars(self).items() if k != "user"}
        # Use model_dump with exclude_none=False to include None values for alternate_email
        user_data = self.user.model_dump(exclude={"id", "state"}, exclude_none=False)
        return {**base, **user_data}


class OrganizationUserReadSummary(BaseSchema):
    id: int
    state: OrganizationState
    user: UserReadSummary

    @model_serializer
    def flatten_user(self) -> dict[str, Any]:
        base = {k: v for k, v in vars(self).items() if k != "user"}
        # Use model_dump with exclude_none=False to include None values for alternate_email
        user_data = self.user.model_dump(exclude={"id", "state"}, exclude_none=False)
        return {**base, **user_data}
