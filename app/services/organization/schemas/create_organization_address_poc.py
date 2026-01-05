from app.constants.enums.organization_enums import OrganizationAddressPocState
from app.services.organization.schemas.organization_address_poc import BaseOrganizationAddressPoc


class OrganizationAddressPocCreateRequestDto(BaseOrganizationAddressPoc):
    state: str = OrganizationAddressPocState.ACTIVE.value


class OrganizationAddressPocCreate(OrganizationAddressPocCreateRequestDto):
    pass


class CreateOrganizationAddressPocResponseDto(BaseOrganizationAddressPoc):
    id: int
    state: str   
