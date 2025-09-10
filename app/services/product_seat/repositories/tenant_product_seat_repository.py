from sqlalchemy import func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import Select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.product_seat.models.tenant_product_seat import TenantProductSeat
from app.services.product_seat.schema.tenant_product_seat_schema import (
    TenantProductSeatCreate,
    TenantProductSeatRead,
    TenantProductSeatUpdate,
)


class TenantProductSeatRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantProductSeat)

    async def create_tenant_product_seat(self, payload: TenantProductSeatCreate) -> TenantProductSeatRead:
        """Create a new tenant product seat"""
        try:
            product_seat_data = payload.to_dict()
            tenant_product_seat = TenantProductSeat(**product_seat_data)
            tenant_product_seat = await self.add_and_flush(tenant_product_seat)
            return TenantProductSeatRead.model_validate(tenant_product_seat)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Error creating tenant product seat: {e!s}") from e

    async def update_tenant_product_seat(self, update_dto: TenantProductSeatUpdate) -> TenantProductSeatRead:
        try:
            # Find the existing product seat
            product_seat = await self.find_by_id(update_dto.id)
            if not product_seat:
                raise AppDatabaseError(f"Tenant product seat with id {update_dto.id} not found")

            # Update only provided fields
            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(product_seat, field):
                    setattr(product_seat, field, value)

            await self.db_session.flush()
            return TenantProductSeatRead.model_validate(product_seat)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Error updating tenant product seat: {e!s}") from e

