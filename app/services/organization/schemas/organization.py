from typing import Optional

from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationState

class BaseOrganization(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: Optional[int] = None

class OrganizationCreate(BaseOrganization):
    state: OrganizationState = OrganizationState.ACTIVE.value

class OrganizationRead(BaseOrganization):
    id: int
    state: OrganizationState

