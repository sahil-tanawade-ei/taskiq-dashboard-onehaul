from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_address import OrganizationAddress
from app.services.organization.schemas.create_organization_address import OrganizationAddressCreate
from app.services.organization.schemas.organization_address import OrganizationAddressRead


class OrganizationAddressRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationAddress)

    async def create_address(self, dto: OrganizationAddressCreate) -> OrganizationAddressRead:
        try:
            address = OrganizationAddress(**dto.to_dict())
            address = await self.add_and_flush(address)
            return OrganizationAddressRead.model_validate(address.to_dict())
        except Exception as e:
            raise AppDatabaseError(message="Failed to create organization address", details={"error": str(e)})

    async def update_address(self, address: OrganizationAddress, update_data: dict) -> OrganizationAddressRead:
        try:
            for key, value in update_data.items():
                if hasattr(address, key):
                    setattr(address, key, value)
            await self.update_and_flush(address)
            return OrganizationAddressRead.model_validate(address)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update organization address", details={"error": str(e)}) from e
