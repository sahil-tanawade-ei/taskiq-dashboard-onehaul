from datetime import UTC, datetime

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.rms_enums import SeaFclFreightRateServiceRateSourceType
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateCharge,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithChargesSummary,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionRead,
)
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRateResponseDto,
    SearchSeaFclFreightRatesDtoSchema,
    SearchSeaFclFreightRatesResponse,
)


class SearchSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, dto: SearchSeaFclFreightRatesDtoSchema, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.plan = dto.plan
        self.filters = dto.filters
        self.repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> SearchSeaFclFreightRateResponseDto:
        await self.enrich_plan()

        today = datetime.now(UTC)
        validity_start = self.filters.validity_start
        max_date = max(today, validity_start) if validity_start else today
        query = (
            select(SeaFclFreightRate)
            .options(
                selectinload(SeaFclFreightRate.rate_detail),
                selectinload(SeaFclFreightRate.current_rate_version)
                .selectinload(SeaFclFreightRateVersion.services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges)
                .selectinload(SeaFclFreightRateCharge.tenant_charge_code),

                with_loader_criteria(
                    SeaFclFreightRateService,
                    or_(
                        SeaFclFreightRateService.sea_fcl_freight_rate_charges.any(),
                        SeaFclFreightRateService.rate_source_type
                        == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value,
                    ),
                    include_aliases=True
                ),

            ).where(
                SeaFclFreightRate.container_id.in_(self.filters.container_id),
                SeaFclFreightRate.current_rate_version.has(
                    SeaFclFreightRateVersion.validity_end_date > max_date
                ),
                SeaFclFreightRate.rate_detail.has(
                    procuring_entity_id=self.filters.tenant_entity_id
                )
            )
        )

        query = self.apply_route_filters(query)

        results = await self.repo.execute_query(query)

        for r in results:
            # access current rate version
            crv = getattr(r, "current_rate_version", None)
            if crv:
                services = getattr(crv, "services", []) or []
                for svc in services:
                    # access charges to ensure they are loaded
                    charges = getattr(svc, "sea_fcl_freight_rate_charges", []) or []
                    for ch in charges:
                        # touch tenant_charge_code to ensure it's attached/loaded
                        _ = getattr(ch, "tenant_charge_code", None)

        rates = self.build_response(results)

        return SearchSeaFclFreightRateResponseDto(rates=rates)

    async def enrich_plan(self):
        await enrich_plan(self)

    @staticmethod
    def build_response(results):
        response = []
        for result in results:
            rates_read_dto = SearchSeaFclFreightRatesResponse.model_validate(result)
            rates_read_dto.owning_entity_id = result.rate_detail.owning_entity_id
            rates_read_dto.procuring_entity_id = result.rate_detail.procuring_entity_id
            rates_read_dto.version_data = SeaFclFreightRateVersionRead.model_validate(
                result.current_rate_version
            )
            services = result.current_rate_version.services

            rates_read_dto.services = [
                SeaFclFreightRateServiceReadSummaryWithChargesSummary.model_validate(service) for
                service in services
            ]

            rates_read_dto.service_provider_id = result.rate_detail.organization_id

            response.append(rates_read_dto)
        return response

    def apply_route_filters(self, query):
        o = self.plan["origin"]
        d = self.plan["destination"]

        conditions = [
            SeaFclFreightRate.origin_location_id.in_(o["location_ids"]),
            SeaFclFreightRate.origin_main_port_id.in_(o["main_port_ids"]),

            SeaFclFreightRate.destination_location_id.in_(d["location_ids"]),
            SeaFclFreightRate.destination_main_port_id.in_(d["main_port_ids"]),

            SeaFclFreightRate.commodity_id.in_(
                self.plan["commodity_ids"]
            ),
        ]

        if o["leg1_location_id"] is None:
            conditions.append(
                SeaFclFreightRate.origin_leg1_location_id.is_(None)
            )
        else:
            conditions.append(
                SeaFclFreightRate.origin_leg1_location_id.in_(
                    o["leg1_location_ids"]
                )
            )

        # ─── DESTINATION LEG1 ───
        if d["leg1_location_id"] is None:
            conditions.append(
                SeaFclFreightRate.destination_leg1_location_id.is_(None)
            )
        else:
            conditions.append(
                SeaFclFreightRate.destination_leg1_location_id.in_(
                    d["leg1_location_ids"]
                )
            )

        return query.where(and_(*conditions))


async def enrich_plan(self):
    o = self.plan["origin"]
    d = self.plan["destination"]

    # ─── ORIGIN ───
    o["location_ids"] = await resolve_location_ids(
        self.db_session, o["location_id"]
    )

    o["main_port_ids"] = await resolve_location_ids(
        self.db_session, o["main_port_id"]
    )

    if o["leg1_location_id"] is not None:
        o["leg1_location_ids"] = await resolve_location_ids(
            self.db_session, o["leg1_location_id"]
        )

    # ─── DESTINATION ───
    d["location_ids"] = await resolve_location_ids(
        self.db_session, d["location_id"]
    )

    d["main_port_ids"] = await resolve_location_ids(
        self.db_session, d["main_port_id"]
    )

    if d["leg1_location_id"] is not None:
        d["leg1_location_ids"] = await resolve_location_ids(
            self.db_session, d["leg1_location_id"]
        )

    # ─── COMMODITY ───
    self.plan["commodity_ids"] = await resolve_commodity_ids(
        self.db_session,
        self.filters.commodity_id,
    )


async def resolve_commodity_ids(db, commodity_id: int) -> set[int]:
    ids = {commodity_id}

    result = await db.execute(
        select(
            TenantCommodityMapping.parent_tenant_commodity_id,
            TenantCommodityMapping.child_tenant_commodity_id,
        ).where(
            TenantCommodityMapping.is_deleted.is_(False),
            TenantCommodityMapping.state == "active",
            or_(
                TenantCommodityMapping.child_tenant_commodity_id == commodity_id
            ),
        )
    )

    for parent_id, child_id in result.all():
        if parent_id:
            ids.add(parent_id)

    return ids


async def resolve_location_ids(db, location_id: int) -> set[int]:
    ids = {location_id}

    result = await db.execute(
        select(
            TenantLocationMapping.parent_location_id,
            TenantLocationMapping.child_location_id,
        ).where(
            TenantLocationMapping.state == "active",
            or_(
                TenantLocationMapping.child_location_id == location_id
            ),
        )
    )
    for parent_id, child_id in result.all():
        ids.add(parent_id)

    return ids
