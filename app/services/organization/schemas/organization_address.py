from app.constants.enums.organization_enums import OrganizationAddressType
from app.extensions.base_schema import BaseSchema


class BaseOrganizationAddress(BaseSchema):
    name: str
    address_types: list[OrganizationAddressType]
    is_sez: bool = False
    tax_number: str | None = None
    address_line_1: str
    address_line_2: str | None = None
    city_id: int | None = None
    address_state_id: int | None = None
    country_id: int | None = None
    postal_code_id: int | None = None
    tags: list[str] | None = None


class OrganizationAddressRead(BaseSchema):
    id: int
    organization_persona_id: int
    state: str


class OrganizationAddressReadSummary(BaseSchema):
    id: int
    name: str
    address_types: list[str]
    is_sez: bool
    tax_number: str
    address_line_1: str
    address_line_2: str | None
    city_id: int
    address_state_id: int
    country_id: int
    postal_code_id: int
    tags: list[str] | None
    state: str

