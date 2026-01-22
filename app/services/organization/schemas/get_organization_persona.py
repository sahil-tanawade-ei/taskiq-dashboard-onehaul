from datetime import datetime

from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.tenant.schemas.tenant_entity import TenantEntityReadSummary


class GetOrganizationPersonaRequestDto(BaseSchema):
    organization_persona_id: int
    tenant_entity_id: int


class GetOrganizationPersonaResponseDto(BaseSchema):
    id: int
    organization_id: int
    blocked_reason: str | None = None
    persona_type: str
    display_id: str
    tenant_entity: TenantEntityReadSummary | None = None
    organization: OrganizationReadSummary | None = None
    business_name: str | None = None
    business_type: str | None = None
    state: str
    created_at: datetime
    updated_at: datetime

