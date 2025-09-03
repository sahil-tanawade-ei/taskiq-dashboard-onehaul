from datetime import datetime

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateSource
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.rms.schemas.rate_document import RateDocumentSummary
from app.services.rms.schemas.rate_one_assist_detail import RateOneAssistDetailRead
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import (
    SeaFclFreightRateReadSummary,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityReadSummary
from app.services.users.schemas.user_schema import UserRead


class GetRateDetailRequest(BaseSchema):
    id: int


class GetRateDetailResponse(BaseSchema):
    id: int
    organization: OrganizationReadSummary
    organization_user: OrganizationUserReadSummary
    rate_source: RateSource
    rate_source_id: str | None = None
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    procuring_entity: TenantEntityReadSummary
    procured_by_user: UserRead
    added_by_user: UserRead
    remarks: str | None = None
    primary_service: ServiceType
    rate_proofs: list[RateDocumentSummary] | None = None
    sea_fcl_freight_rates: list[SeaFclFreightRateReadSummary] | None = None
    rate_one_assist_detail: RateOneAssistDetailRead | None = None
