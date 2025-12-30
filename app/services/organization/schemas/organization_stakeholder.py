from app.extensions.base_schema import BaseSchema
from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.services.organization.models import organization
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.tenant.schemas.tenant_user_functional_mapping import TenantUserFunctionalMappingRead
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsRead
from pydantic import model_serializer
from typing import Any
from datetime import datetime


class ReportingManagerSummary(BaseSchema):
    id: int
    name: str
    email: str


class FunctionalMappingWithRelations(BaseSchema):
    id: int
    state: str
    tenant_entity_id: int
    tenant_user_id: int
    tenant_id: int
    platform_mode: str
    tenant_entity_branch_id: int | None = None
    tenant_product_unit_id: int | None = None
    tenant_entity_branch: TenantEntityBranchReadSummary | None = None
    tenant_product_unit: TenantProductUnitsRead | None = None
    reporting_managers: list[ReportingManagerSummary] = []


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
    organization_user: UserReadSummary | None
    stakeholder_rm_ids: list[int] | None = None
    functional_mapping_id: int | None = None
    functional_mapping: FunctionalMappingWithRelations | None = None
    service_type: str | None = None
    stakeholder_type: str
    created_at: datetime
    state: str = OrganizationStakeholderState.ACTIVE.value
