from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_address_repository import (
    OrganizationAddressRepository,
)
from app.services.organization.schemas.create_organization_entity_address import (
    CreateOrganizationEntityAddressRequestDto,
    CreateOrganizationEntityAddressResponseDto,
)


class CreateOrganizationEntityAddress(AsyncBaseCommand):
    """
    Creates an OrganizationAddress for a specific organization persona.
    This command does NOT handle POC logic directly.
    """

    def __init__(self, request_dto: CreateOrganizationEntityAddressRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)
        self.address_repo = OrganizationAddressRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationEntityAddressResponseDto:
        address = self.request_dto.address
        address_data = address.to_dict()
        
        # Map address_state to state for the model (since model uses 'state' for address state/province)
        if 'address_state' in address_data:
            address_data['state'] = address_data.pop('address_state')
        
        address_row = await self.address_repo.create_address(
            dto={
                "organization_persona_id": self.request_dto.organization_persona_id,
                **address_data,
            }
        )

        return CreateOrganizationEntityAddressResponseDto(organization_address_id=address_row.id)

