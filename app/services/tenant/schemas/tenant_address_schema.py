from app.extensions.base_schema import BaseSchema


class BaseTenantAddress(BaseSchema):
    primary_address_line: str
    secondary_address_line: str | None = None
    country_id: int
    postal_code: str | None = None
    postal_code_id: int | None = None


class TenantAddressCreate(BaseTenantAddress):
    pass


class TenantAddressRead(BaseTenantAddress):
    id: int
    # Add any relationship fields here if needed
    # country: TenantLocationReadSummary | None = None
    # postal_code_location: TenantLocationReadSummary | None = None


class TenantAddressUpdate(BaseSchema):
    id: int
    primary_address_line: str | None = None
    secondary_address_line: str | None = None
    country_id: int | None = None
    postal_code: str | None = None
    postal_code_id: int | None = None


class TenantAddressReadSummary(BaseSchema):
    id: int
    primary_address_line: str
    country_id: int
    postal_code: str | None = None
