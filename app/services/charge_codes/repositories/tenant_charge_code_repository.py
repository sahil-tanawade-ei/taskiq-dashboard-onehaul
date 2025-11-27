from datetime import datetime
from typing import cast

from sqlalchemy import Select, or_, literal
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.schemas.tenant_charge_code import (
    TenantChargeCodeCreate,
    TenantChargeCodeRead,
    TenantChargeCodeUpdate,
)
from app.constants.enums.charge_code_enums import TenantChargeCodeState


class TenantChargeCodeRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantChargeCode)

    async def create_tenant_charge_code(self, dto: TenantChargeCodeCreate) -> TenantChargeCodeRead:
        tenant_charge_code = TenantChargeCode(**dto.to_dict())
        try:
            await self.add_and_flush(tenant_charge_code)
            return TenantChargeCodeRead.model_validate(tenant_charge_code)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create tenant charge code", details={"error": str(e)})

    async def update_tenant_charge_code(self, dto: TenantChargeCodeUpdate) -> TenantChargeCodeRead:
        tenant_charge_code = await self.find_by_id(dto.id)

        if not tenant_charge_code:
            raise AppDatabaseError(message="Tenant charge code not found", details={"id": dto.id})

        update_fields = dto.to_dict(exclude_unset=True, exclude={'id'})

        for field, value in update_fields.items():
            setattr(tenant_charge_code, field, value)

        try:
            await self.update_and_flush(tenant_charge_code)
            return TenantChargeCodeRead.model_validate(tenant_charge_code)
        except Exception as e:
            raise AppDatabaseError(message="Failed to update tenant charge code", details={"error": str(e)})

    async def get_existing_utility_charge_code_ids(self) -> list[int]:
        try:
            query = select(TenantChargeCode.utility_charge_code_id).where(
                TenantChargeCode.utility_charge_code_id.is_not(None)
            )

            result = await self.db_session.execute(query)

            return cast(list[int], result.scalars().all())
        except SQLAlchemyError as e:
            message = "Failed to fetch tenant charge code ids"
            raise AppDatabaseError(message=message, details={"error": str(e)}) from e

    async def fetch_mandatory_service_charge_codes(self, tenant_entity_ids_list: list[int] | None = None) -> list[dict]:
        try:
            query = (
                select(
                    TenantChargeCodeService.service_type,
                    TenantChargeCode.code,
                    TenantChargeCode.id,
                    TenantChargeCode.default_unit,
                    TenantChargeCodeService.applicability,
                )
                .select_from(TenantChargeCode)
                .join(TenantChargeCodeService, TenantChargeCodeService.tenant_charge_code_id == TenantChargeCode.id)
                .where(TenantChargeCodeService.is_mandatory.is_(True))
            )

            tenant_entity_ids = TenantChargeCode.tenant_entity_ids

            if tenant_entity_ids_list:
                overlap_conditions = [tenant_entity_ids.any(item) for item in tenant_entity_ids_list]

                query.where(
                    or_(
                        *overlap_conditions,
                        tenant_entity_ids.is_(None),
                        tenant_entity_ids == literal([]),
                    )
                )

            result = await self.db_session.execute(query)
            rows = result.mappings().all()
            return [dict(r) for r in rows]

        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch mandatory service charges",
                details={"error": str(e)}
            )

    async def find_by_service_type(self, service_type: str, charge_code_id: int) -> TenantChargeCodeRead | None:
        query = (
            select(TenantChargeCode)
            .join(TenantChargeCodeService)
            .where(TenantChargeCodeService.service_type == service_type)
            .where(TenantChargeCode.id == charge_code_id)
        )

        try:
            result = await self.execute_query(query)
            if result:
                return TenantChargeCodeRead.model_validate(result[0])
            return None
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch tenant charge codes by service type",
                details={"error": str(e)},
            ) from e

    async def deactivate_tenant_charge_code(self, tenant_charge_code_id: int) -> TenantChargeCodeRead:

        try:
            tenant_charge_code = await self.find_by_id(tenant_charge_code_id)
            if not tenant_charge_code:
                raise AppDatabaseError(message="Tenant charge code not found", details={"id": tenant_charge_code_id})

            tenant_charge_code.state = TenantChargeCodeState.INACTIVE.value
            tenant_charge_code = await self.update_columns(tenant_charge_code)

            return TenantChargeCodeRead.model_validate(tenant_charge_code)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to deactivate tenant charge code", details={"error": str(e)}) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                TenantChargeCode.name.ilike(f"%{search_query}%"),
                TenantChargeCode.code.ilike(f"%{search_query}%")
            )
        )

    @staticmethod
    def apply_tenant_entity_ids_filter(query: Select, search_query: list[int]) -> Select:
        tenant_entity_ids = TenantChargeCode.tenant_entity_ids

        if not search_query:
            return query

        overlap_conditions = [tenant_entity_ids.any(item) for item in search_query]

        return query.where(
            or_(
                *overlap_conditions,
                tenant_entity_ids.is_(None),
                tenant_entity_ids == literal([]),
            )
        )

    @staticmethod
    def apply_service_type_filter(query: Select, service_type: str | list[str]) -> Select:
        service_types = [service_type] if isinstance(service_type, str) else service_type

        if service_types:
            query = query.join(TenantChargeCode.services).where(
                TenantChargeCodeService.service_type.in_(service_types)
            )
        return query

    @staticmethod
    def apply_start_date_filter(query: Select, start_date) -> Select:
        if not start_date:
            return query
        if isinstance(start_date, str):
            try:
                start_date = datetime.fromisoformat(start_date)
            except ValueError:
                raise ValueError("start_date must be a datetime or ISO-format string")

        return query.where(TenantChargeCode.created_at >= start_date)

    @staticmethod
    def apply_end_date_filter(query: Select, end_date) -> Select:
        if not end_date:
            return query
        if isinstance(end_date, str):
            try:
                end_date = datetime.fromisoformat(end_date)
            except ValueError:
                raise ValueError("end_date must be a datetime or ISO-format string")

        return query.where(TenantChargeCode.created_at <= end_date)

    @staticmethod
    def apply_oh_tenant_id_filter(query: Select, oh_tenant_id: int) -> Select:
        if not oh_tenant_id:
            return query

    @staticmethod
    def apply_charge_code_state_filter(query: Select, charge_code_state: str | list[str] = None) -> Select:
        if not charge_code_state:
            return query
        if isinstance(charge_code_state, str):
            charge_code_state = [charge_code_state]
        return query.where(TenantChargeCode.state.in_(charge_code_state))
