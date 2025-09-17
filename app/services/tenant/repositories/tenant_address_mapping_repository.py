from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_address_mapping import TenantAddressMapping
from app.services.tenant.schemas.tenant_address_mapping_schema import (
    TenantAddressMappingCreate,
    TenantAddressMappingRead,
    TenantAddressMappingUpdate,
)


class TenantAddressMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantAddressMapping)

    async def create_mapping(self, create_dto: TenantAddressMappingCreate) -> TenantAddressMappingRead:
        """Create a new tenant address mapping"""
        try:
            mapping_data = create_dto.to_dict()
            tenant_address_mapping = TenantAddressMapping(**mapping_data)
            tenant_address_mapping = await self.add_and_flush(tenant_address_mapping)
            return TenantAddressMappingRead.model_validate(tenant_address_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant address mapping: {e!s}") from e

    async def update_mapping(self, update_dto: TenantAddressMappingUpdate) -> TenantAddressMappingRead:
        """Update an existing tenant address mapping"""
        try:
            # Find the existing mapping
            mapping = await self.find_by_id(update_dto.id)
            if not mapping:
                raise AppDatabaseError(f"Tenant address mapping with id {update_dto.id} not found")

            # Update only provided fields
            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(mapping, field):
                    setattr(mapping, field, value)

            await self.db_session.flush()
            return TenantAddressMappingRead.model_validate(mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant address mapping: {e!s}") from e

