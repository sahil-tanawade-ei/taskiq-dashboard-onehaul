from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_address import TenantAddress
from app.services.tenant.schemas.tenant_address_schema import (
    TenantAddressCreate,
    TenantAddressRead,
    TenantAddressUpdate,
)


class TenantAddressRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantAddress)

    async def create_address(self, create_dto: TenantAddressCreate) -> TenantAddressRead:
        """Create a new tenant address"""
        try:
            address_data = create_dto.to_dict()
            tenant_address = TenantAddress(**address_data)
            tenant_address = await self.add_and_flush(tenant_address)
            return TenantAddressRead.model_validate(tenant_address)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant address: {e!s}") from e

    async def update_address(self, update_dto: TenantAddressUpdate) -> TenantAddressRead:
        """Update an existing tenant address"""
        try:
            # Find the existing address
            address = await self.find_by_id(update_dto.id)
            if not address:
                raise AppDatabaseError(f"Tenant address with id {update_dto.id} not found")

            # Update only provided fields
            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(address, field):
                    setattr(address, field, value)

            await self.db_session.flush()
            return TenantAddressRead.model_validate(address)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant address: {e!s}") from e

