from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailState
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location import TenantLocation
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_freight_rates import (
    DirectFilterFields,
    IndirectFilterFields,
    ListSeaFclFreightRateRead,
    ListSeaFclFreightRateRequest,
    ListSeaFclFreightRateResponse,
)


class ListSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: ListSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SeaFclFreightRateRepository(db_session=db_session)
        self.current_entity_id = request.state.current_tenant_entity_id

    async def execute(self) -> ListSeaFclFreightRateResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = (
            select(SeaFclFreightRate)
            .join(
                RateDetail,
                and_(
                    RateDetail.id == SeaFclFreightRate.rate_detail_id,
                    RateDetail.procuring_entity_id == int(self.current_entity_id),
                    RateDetail.state == RateDetailState.ACTIVE.value,
                ),
            )
            .options(
                selectinload(SeaFclFreightRate.rate_detail).selectinload(RateDetail.added_by_user),
                *self._load_tenant_location(SeaFclFreightRate.origin_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.destination_location),
                *self._load_tenant_location(SeaFclFreightRate.movement_via_location),
                selectinload(SeaFclFreightRate.operator),
                selectinload(SeaFclFreightRate.commodity),
                selectinload(SeaFclFreightRate.container),
                selectinload(SeaFclFreightRate.current_rate_version),
                selectinload(SeaFclFreightRate.current_rate_services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges),
            )
        )

        query = self.repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.repo.find_total_count_by_query(query)

        query = self.repo.apply_sorting(query, sort_by, sort_order)
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        rates = await self.repo.execute_query(query)
        await self.repo.set_movement_via_locations(rates)
        return ListSeaFclFreightRateResponse(
            data=[ListSeaFclFreightRateRead.model_validate(rate) for rate in rates],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _load_tenant_location(path):
        return [
            selectinload(path),
            selectinload(path).selectinload(TenantLocation.region),
            selectinload(path).selectinload(TenantLocation.sub_region),
            selectinload(path).selectinload(TenantLocation.country),
        ]
