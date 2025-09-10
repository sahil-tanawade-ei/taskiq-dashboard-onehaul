from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_product_seat_mapping import TenantProductSeatMapping
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
    TenantProductSeatMappingRead,
    TenantProductSeatMappingUpdate,
)


class TenantProductSeatMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantProductSeatMapping)

    async def create_mapping(self, create_dto: TenantProductSeatMappingCreate) -> TenantProductSeatMappingRead:
        """Create a new tenant product seat mapping"""
        try:
            mapping_data = create_dto.to_dict()
            breakpoint()
            tenant_product_seat_mapping = TenantProductSeatMapping(**mapping_data)
            tenant_product_seat_mapping = await self.add_and_flush(tenant_product_seat_mapping)
            return TenantProductSeatMappingRead.model_validate(tenant_product_seat_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant product seat mapping: {e!s}") from e

    async def update_mapping(self, update_dto: TenantProductSeatMappingUpdate) -> TenantProductSeatMappingRead:
        """Update an existing tenant product seat mapping"""
        try:
            # Find the existing mapping
            mapping = await self.find_by_id(update_dto.id)
            if not mapping:
                raise AppDatabaseError(f"Tenant product seat mapping with id {update_dto.id} not found")

            # Update only provided fields
            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(mapping, field):
                    setattr(mapping, field, value)

            await self.db_session.flush()
            return TenantProductSeatMappingRead.model_validate(mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant product seat mapping: {e!s}") from e

