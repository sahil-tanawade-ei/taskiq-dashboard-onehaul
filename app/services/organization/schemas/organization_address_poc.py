from app.extensions.base_schema import BaseSchema


class BaseOrganizationAddressPoc(BaseSchema):
    organization_address_id: int
    organization_poc_id: int


class OrganizationAddressPocRead(BaseSchema):
    id: int
    organization_address_id: int
    organization_poc_id: int
    state: str
