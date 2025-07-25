from typing import cast

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeCreate


class TenantChargeCodeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantChargeCode)

    async def create_tenant_charge_code(self, dto: TenantChargeCodeCreate):
        tenant_charge_code = TenantChargeCode(**dto.to_dict())

        try:
            tenant_charge_code = await self.add_and_flush(tenant_charge_code)
            return tenant_charge_code
        except Exception as e:
            raise AppDatabaseError(message="Failed to create tenant charge code", details={"error": str(e)})

    async def get_existing_utility_charge_code_ids(self) -> list[int]:
        try:
            query = select(TenantChargeCode.utility_charge_code_id).where(
                TenantChargeCode.utility_charge_code_id.is_not(None)
            )

            result = await self.db_session.execute(query)
            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            message = f"Failed to fetch tenant charge code ids"
            raise AppDatabaseError(message=message, details={"error": str(e)}) from e
