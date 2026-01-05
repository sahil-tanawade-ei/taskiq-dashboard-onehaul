from datetime import datetime

from app.constants.enums.organization_enums import OrganizationPersonaType, OrganizationState
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.tenant.schemas.tenant_entity import TenantEntityReadSummary   
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderReadSummary
from app.constants.enums.organization_enums import OrganizationKycState, OrganizationActivationState


class BaseOrganizationPersona(BaseSchema):
    organization_id: int
    persona_type: OrganizationPersonaType


class OrganizationPersonaRead(BaseOrganizationPersona):
    id: int
    tenant_entity_id: int | None = None
    state: OrganizationState


class OrganizationPersonaReadSummary(BaseSchema):
    id: int
    organization_id: int
    display_id: str
    persona_type: OrganizationPersonaType
    kyc_state: OrganizationKycState
    activation_state: OrganizationActivationState
    # tenant_entity: TenantEntityReadSummary | None = None
    organization: OrganizationReadSummary | None = None
    business_name: str | None = None
    business_type: str | None = None
    state: str | None = None
    # organization_users: list[OrganizationUserReadSummary] | None = None
    # organization_stakeholders: list[OrganizationStakeholderReadSummary] | None = None
    account_owner: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
