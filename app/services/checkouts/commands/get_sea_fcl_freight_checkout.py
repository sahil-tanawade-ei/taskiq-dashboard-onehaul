import asyncio
from collections import defaultdict
from collections.abc import Iterable
from typing import Any, TypeVar

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import (
    CheckoutRouteServiceScope,
    CheckoutSeaFclFreightState,
    CheckoutType,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.models.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminService,
)
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightService,
)
from app.services.checkouts.models.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalService,
)
from app.services.checkouts.models.checkout_route import CheckoutRoute
from app.services.checkouts.models.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightService,
)
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
from app.services.checkouts.schemas.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodityRead,
)
from app.services.checkouts.schemas.checkout_service_charge import (
    CheckoutServiceChargeReadWithChargeDetail,
)
from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckoutRequest,
    GetSeaFclFreightCheckoutResponse,
    ResponseCheckoutRouteDetails,
    ResponseContainer,
)

T = TypeVar("T", bound=BaseModel)


class GetSeaFclFreightCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetSeaFclFreightCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_fcl_repo = CheckoutSeaFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightCheckoutResponse | None:
        query = (
            select(CheckoutSeaFclFreightService)
            .where(
                CheckoutSeaFclFreightService.checkout_id == self.request_dto.checkout_id,
                CheckoutSeaFclFreightService.state == CheckoutSeaFclFreightState.ACTIVE.value,
            )
            .options(
                selectinload(CheckoutSeaFclFreightService.origin_location),
                selectinload(CheckoutSeaFclFreightService.destination_location),
                selectinload(CheckoutSeaFclFreightService.operator),
                selectinload(CheckoutSeaFclFreightService.commodity),

                selectinload(CheckoutSeaFclFreightService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.haulage_fcl_freight_services)
                .selectinload(CheckoutHaulageFclFreightService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.document_and_admin_services)
                .selectinload(CheckoutDocumentAndAdminService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.port_and_terminal_services)
                .selectinload(CheckoutPortAndTerminalService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.checkout).options(
                    selectinload(Checkout.routes),
                    selectinload(Checkout.sea_fcl_freight_checkouts)
                    .selectinload(SeaFclFreightCheckout.container_commodity_mappings)
                ),
            )
        )

        result = await self.checkout_fcl_repo.execute_query(query)

        if not result:
            return None

        primary_service = result[0]
        target_currency = primary_service.checkout.currency

        all_charges = self._collect_all_charges(result)

        await self._batch_process_charges(all_charges, target_currency)

        haulage_services = [s for item in result for s in item.haulage_fcl_freight_services]
        port_services = [s for item in result for s in item.port_and_terminal_services]
        doc_services = [s for item in result for s in item.document_and_admin_services]

        async with asyncio.TaskGroup() as tg:
            primary_task = tg.create_task(
                self._build_service_models(result, CheckoutSeaFclFreightServiceWithChargesRead)
            )
            haulage_task = tg.create_task(
                self._build_service_models(haulage_services, CheckoutHaulageFclFreightServiceWithChargesRead)
            )
            port_task = tg.create_task(
                self._build_service_models(port_services, CheckoutPortAndTerminalServiceWithChargesRead)
            )
            doc_task = tg.create_task(
                self._build_service_models(doc_services, CheckoutDocumentAndAdminServiceWithChargesRead)
            )
            route_task = tg.create_task(
                self._get_routes_details(primary_service.checkout.routes, primary_service)
            )

        latest_booking = next(iter(primary_service.checkout.sea_fcl_freight_checkouts or []), None)
        booking_details = self._build_booking_details(latest_booking, primary_service.checkout)

        return GetSeaFclFreightCheckoutResponse.model_validate({
            "origin_port": primary_service.origin_location,
            "destination_port": primary_service.destination_location,
            "containers": self._build_containers(result),
            "commodity": primary_service.commodity,
            "operator": primary_service.operator,
            "cargo_weight": primary_service.cargo_weight,
            "movement_type": primary_service.movement_type,
            "primary_services": primary_task.result(),
            "routes": route_task.result(),
            "additional_services": {
                "haulage_fcl_freight": haulage_task.result(),
                "port_and_terminal": port_task.result(),
                "document_and_admin": doc_task.result(),
            },
            **booking_details
        })

    @staticmethod
    def _collect_all_charges(items: list[CheckoutSeaFclFreightService]) -> list[CheckoutServiceCharge]:
        charges = []
        for item in items:
            charges.extend(item.charges)
            for service in item.haulage_fcl_freight_services:
                charges.extend(service.charges)
            for service in item.port_and_terminal_services:
                charges.extend(service.charges)
            for service in item.document_and_admin_services:
                charges.extend(service.charges)
        return charges

    async def _batch_process_charges(self, charges: list[CheckoutServiceCharge], target_curr: str):
        if not charges:
            return

        async with asyncio.TaskGroup() as tg:
            for charge in charges:
                tg.create_task(self._process_single_charge(charge, target_curr))

    async def _process_single_charge(self, charge: CheckoutServiceCharge, target_curr: str):
        charge_dto = CheckoutServiceChargeReadWithChargeDetail.model_validate(charge)

        await charge_dto.calculate_total_price(self.db_session)
        await charge_dto.calculate_amount_in_currency(self.db_session, target_curr)
        await charge_dto.per_unit_price_in_currency(self.db_session, target_curr)

        charge.total_price = getattr(charge_dto, 'total_price', 0)
        charge.total_price_in_checkout_currency = getattr(charge_dto, 'total_price_in_checkout_currency', 0)
        charge.per_unit_price_in_checkout_currency = getattr(charge_dto, 'per_unit_price_in_checkout_currency', None)

    @staticmethod
    async def _build_service_models(data: Iterable[Any], model_cls: type[T]) -> list[T]:
        return [model_cls.model_validate(s) for s in data]

    @staticmethod
    def _build_containers(items: list[CheckoutSeaFclFreightService]) -> list[ResponseContainer]:
        return [
            ResponseContainer(
                container_type=item.container_type,
                container_size=item.container_size,
                container_count=item.container_count,
            ) for item in items
        ]

    @staticmethod
    def _build_booking_details(latest_booking, checkout: Checkout) -> dict:
        return {
            "preferred_sailing_date": getattr(latest_booking, "preferred_sailing_date", None),
            "remarks": getattr(latest_booking, "remarks", None),
            "container_commodity_mappings": [
                CheckoutSeaFclFreightServiceCommodityRead.model_validate(c)
                for c in (latest_booking.container_commodity_mappings if latest_booking else [])
            ],
            "is_bookable": (
                    not latest_booking or
                    checkout.checkout_type != CheckoutType.SINGLE.value
            )
        }

    @staticmethod
    async def _get_routes_details(
            routes: list[CheckoutRoute], primary_service: CheckoutSeaFclFreightService
    ) -> list[ResponseCheckoutRouteDetails]:
        primary_route = next(
            (r for r in routes if
             r.service_id == primary_service.id and r.service_type == ServiceType.SEA_FCL_FREIGHT.value),
            None
        )
        if not primary_route:
            return []

        service_map = {
            ServiceType.HAULAGE_FREIGHT.value: {
                s.id: s for s in primary_service.haulage_fcl_freight_services
            },
            ServiceType.PORT_AND_TERMINAL.value: {
                s.id: s for s in primary_service.port_and_terminal_services
            },
            ServiceType.DOCUMENTS_AND_ADMIN.value: {
                s.id: s for s in primary_service.document_and_admin_services
            }
        }

        relevant_routes = sorted(
            [primary_route] + [
                r for r in routes
                if r.primary_service_id == primary_service.id
                   and r.service_scope == CheckoutRouteServiceScope.ROUTE.value
            ],
            key=lambda r: r.sequence
        )

        point_routes_by_origin = defaultdict(list)
        point_routes_by_dest = defaultdict(list)
        for r in routes:
            if r.primary_service_id == primary_service.id and r.service_scope == CheckoutRouteServiceScope.POINT.value:
                point_routes_by_origin[r.origin_location_id].append(ServiceType(r.service_type))
                point_routes_by_dest[r.origin_location_id].append(ServiceType(r.service_type))

        details = []
        for route in relevant_routes:
            stype_val = route.service_type

            if stype_val == ServiceType.SEA_FCL_FREIGHT.value:
                instance = primary_service
                applicability = None
            else:
                instance = service_map.get(stype_val, {}).get(route.service_id)
                if not instance:
                    continue
                applicability = (
                    ChargeCodeApplicability.ORIGIN.value
                    if route.sequence < primary_route.sequence
                    else ChargeCodeApplicability.DESTINATION.value
                )

            details.append(ResponseCheckoutRouteDetails.model_validate({
                "origin_location": instance.origin_location,
                "destination_location": instance.destination_location,
                "service_type": ServiceType(stype_val),
                "origin_services": point_routes_by_origin[route.origin_location_id],
                "destination_services": point_routes_by_dest[route.destination_location_id],
                "applicability": applicability,
            }))

        return details
