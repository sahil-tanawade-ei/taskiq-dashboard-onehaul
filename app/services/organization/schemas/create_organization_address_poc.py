from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_address_poc import BaseOrganizationAddressPoc
from app.constants.enums.organization_enums import OrganizationAddressPocState


class OrganizationAddressPocCreateRequestDto(BaseOrganizationAddressPoc):
    state: str = OrganizationAddressPocState.ACTIVE.value


class OrganizationAddressPocCreate(OrganizationAddressPocCreateRequestDto):
    pass


class CreateOrganizationAddressPocResponseDto(BaseOrganizationAddressPoc):
    id: int
    state: str   
