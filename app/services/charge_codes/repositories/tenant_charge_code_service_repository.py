from sqlalchemy import Select, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceCreate,
    TenantChargeCodeServiceRead,
    TenantChargeCodeServiceUpdate,
)


class TenantChargeCodeServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=TenantChargeCodeService)

    async def create_charge_code_service(self, dto: TenantChargeCodeServiceCreate) -> TenantChargeCodeServiceRead:
        charge_code_service = await self.find_or_initialized_by(
            {"service_type": dto.service_type,
             "tenant_charge_code_id": dto.tenant_charge_code_id
             })

        update_fields = dto.to_dict(exclude_unset=True)

        for field, value in update_fields.items():
            setattr(charge_code_service, field, value)
        try:
            await self.add_and_flush(charge_code_service)
            return TenantChargeCodeServiceRead.model_validate(charge_code_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create charge code service", details={"error": str(e)})

    async def update_tenant_charge_code_service(self,
                                                dto: TenantChargeCodeServiceUpdate) -> TenantChargeCodeServiceRead:
        charge_code_service = await self.find_by_id(dto.id)

        if not charge_code_service:
            raise AppDatabaseError(message="Charge code service not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={'id'})

        for field, value in update_fields.items():
            setattr(charge_code_service, field, value)

        try:
            await self.update_and_flush(charge_code_service)
            return TenantChargeCodeServiceRead.model_validate(charge_code_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to update charge code service", details={"error": str(e)})

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.join(TenantChargeCodeService.tenant_charge_code).where(
            or_(
                TenantChargeCode.name.ilike(f"%{search_query}%"),
                TenantChargeCode.code.ilike(f"%{search_query}%")
            )
        )

    @staticmethod
    def apply_applicable_at_filter(query: Select, search_query: str | list[str]) -> Select:
        if isinstance(search_query, list):
            pass
        elif isinstance(search_query, str):
            search_query = [search_query]

        if not search_query:
            return query

        if ChargeCodeApplicability.BOTH.value not in search_query:
            search_query = search_query.append(ChargeCodeApplicability.BOTH.value)

        condition = TenantChargeCodeService.applicability.in_(search_query)

        return query.where(condition)
