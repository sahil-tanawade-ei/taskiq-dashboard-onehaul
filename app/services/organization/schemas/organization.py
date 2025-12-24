from app.constants.enums.organization_enums import OrganizationState, OrganizationKycState
from app.extensions.base_schema import BaseSchema


class BaseOrganization(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int


class OrganizationCreate(BaseOrganization):
    tax_number: str
    owning_entity_id: int
    owner_id: int
    state: OrganizationState = OrganizationState.ACTIVE
    kyc_state: OrganizationKycState = OrganizationKycState.PENDING


class OrganizationRead(BaseOrganization):
    id: int
    state: OrganizationState


class CountryReadSummary(BaseSchema):
    id: int
    name: str
    code: str


class OrganizationReadSummary(BaseSchema):
    id: int
    legal_name: str
    trade_name: str
    country_details: CountryReadSummary | None = None
    tax_number: str
    kyc_state: str | None = None

