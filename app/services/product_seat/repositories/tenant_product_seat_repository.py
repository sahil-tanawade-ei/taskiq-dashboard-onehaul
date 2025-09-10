from sqlalchemy import func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import Select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.product_seat.models.tenant_product_seat import TenantProductSeat
from app.services.product_seat.schema.tenant_product_seat_schema import TenantProductSeatCreate


class TenantProductSeatRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantProductSeat)
