from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.services.organization.models import organization
from app.services.users.schemas.user_schema import UserReadSummary
from pydantic import model_serializer
from typing import Any

class BaseOrganizationStakeholder(BaseSchema):
    organization_persona_id: int
    organization_user_id: int
    mapped_to: str
    stakeholder_id: int
    stakeholder_type: str
    stakeholder_rm_ids: list[int] | None = None
    functional_mapping_id: int | None = None
    service_type: str | None = None
    state: str = OrganizationStakeholderState.ACTIVE.value


class OrganizationStakeholderRead(BaseOrganizationStakeholder):
    id: int


class OrganizationStakeholderReadSummary(BaseSchema):
    id: int
    stakeholder_id: int
    stakeholder: UserReadSummary
    organization_user: UserReadSummary
    stakeholder_rm_ids: list[int] | None = None
    functional_mapping_id: int | None = None
    service_type: str | None = None
    stakeholder_type: str
    state: str = OrganizationStakeholderState.ACTIVE.value
