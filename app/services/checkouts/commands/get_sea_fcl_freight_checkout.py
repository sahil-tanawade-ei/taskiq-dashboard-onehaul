import asyncio
from typing import Type, TypeVar, Any, Iterable

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState, CheckoutRouteServiceScope, \
    CheckoutServiceChargeState, CheckoutType
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.models.checkout_document_and_admin_service import CheckoutDocumentAndAdminService
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService
from app.services.checkouts.models.checkout_port_and_terminal_service import CheckoutPortAndTerminalService
from app.services.checkouts.models.checkout_route import CheckoutRoute
from app.services.checkouts.models.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightService
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import CheckoutSeaFclFreightServiceWithChargesRead
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import \
    CheckoutSeaFclFreightServiceCommodityRead
from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckoutRequest,
    GetSeaFclFreightCheckoutResponse,
    ResponseContainer, ResponseCheckoutRouteDetails,
)
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalServiceWithChargesRead,
)
from app.services.checkouts.schemas.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminServiceWithChargesRead,
)

T = TypeVar("T", bound=BaseModel)


class GetSeaFclFreightCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetSeaFclFreightCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_fcl_repo = CheckoutSeaFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightCheckoutResponse | None:
        from sqlalchemy.orm import with_loader_criteria

        query = (
            select(CheckoutSeaFclFreightService)
            .where(
                CheckoutSeaFclFreightService.checkout_id == self.request_dto.checkout_id,
                CheckoutSeaFclFreightService.state == CheckoutSeaFclFreightState.ACTIVE.value,
            )
            .options(
                with_loader_criteria(
                    CheckoutServiceCharge,
                    CheckoutServiceCharge.state == CheckoutServiceChargeState.ACTIVE.value,
                    include_aliases=True,
                ),

                with_loader_criteria(
                    CheckoutHaulageFclFreightService,
                    CheckoutHaulageFclFreightService.state == CheckoutServiceChargeState.ACTIVE.value,
                    include_aliases=True,
                ),
                with_loader_criteria(
                    CheckoutDocumentAndAdminService,
                    CheckoutDocumentAndAdminService.state == CheckoutServiceChargeState.ACTIVE.value,
                    include_aliases=True,
                ),
                with_loader_criteria(
                    CheckoutPortAndTerminalService,
                    CheckoutPortAndTerminalService.state == CheckoutServiceChargeState.ACTIVE.value,
                    include_aliases=True,
                ),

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
                    .selectinload(SeaFclFreightCheckout.container_commodity_mappings),
                ),
            )
        )

        result = await self.checkout_fcl_repo.execute_query(query)
        if not result:
            return None

        primary_service = result[0]
        target_currency = primary_service.checkout.currency

        async with asyncio.TaskGroup() as tg:
            primary_service_task = tg.create_task(
                self._process_services(
                    result,
                    CheckoutSeaFclFreightServiceWithChargesRead,
                    target_currency
                )
            )

            haulage_task = tg.create_task(
                self._process_services(
                    [s for i in result for s in i.haulage_fcl_freight_services],
                    CheckoutHaulageFclFreightServiceWithChargesRead,
                    target_currency
                )
            )
            port_task = tg.create_task(
                self._process_services(
                    [s for i in result for s in i.port_and_terminal_services],
                    CheckoutPortAndTerminalServiceWithChargesRead,
                    target_currency
                )
            )
            doc_task = tg.create_task(
                self._process_services(
                    [s for i in result for s in i.document_and_admin_services],
                    CheckoutDocumentAndAdminServiceWithChargesRead,
                    target_currency
                )
            )
            route_task = tg.create_task(
                self._get_routes_details(primary_service.checkout.routes, primary_service)
            )

        latest_booking = next(iter(primary_service.checkout.sea_fcl_freight_checkouts or []), None)

        booking_details = {
            "preferred_sailing_date": getattr(latest_booking, "preferred_sailing_date", None),
            "remarks": getattr(latest_booking, "remarks", None),
            "container_commodity_mappings": [
                CheckoutSeaFclFreightServiceCommodityRead.model_validate(c)
                for c in (latest_booking.container_commodity_mappings if latest_booking else [])
            ],
            "is_bookable": (
                    not latest_booking or
                    primary_service.checkout.checkout_type != CheckoutType.SINGLE.value
            )
        }

        return GetSeaFclFreightCheckoutResponse.model_validate({
            "origin_port": primary_service.origin_location,
            "destination_port": primary_service.destination_location,
            "containers": self._build_containers(result),
            "commodity": primary_service.commodity,
            "operator": primary_service.operator,
            "cargo_weight": primary_service.cargo_weight,
            "movement_type": primary_service.movement_type,
            "primary_services": primary_service_task.result(),
            "routes": route_task.result(),
            "additional_services": {
                "haulage_fcl_freight": haulage_task.result(),
                "port_and_terminal": port_task.result(),
                "document_and_admin": doc_task.result(),
            },
            **booking_details
        })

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

        relevant_routes = sorted(
            [primary_route] + [
                r for r in routes
                if
                r.primary_service_id == primary_service.id and r.service_scope == CheckoutRouteServiceScope.ROUTE.value
            ],
            key=lambda r: r.sequence
        )

        point_routes = [
            r for r in routes
            if r.primary_service_id == primary_service.id and r.service_scope == CheckoutRouteServiceScope.POINT.value
        ]

        details = []
        mapping = {
            ServiceType.HAULAGE_FREIGHT.value: "haulage_fcl_freight_services",
            ServiceType.PORT_AND_TERMINAL.value: "port_and_terminal_services",
            ServiceType.DOCUMENTS_AND_ADMIN.value: "document_and_admin_services"
        }

        for route in relevant_routes:
            stype_val = route.service_type

            if stype_val == ServiceType.SEA_FCL_FREIGHT.value:
                instance = primary_service
                applicability = None
            else:
                attr_name = mapping.get(stype_val)
                services_list = getattr(primary_service, attr_name, []) if attr_name else []
                instance = next((s for s in services_list if s.id == route.service_id), None)

                applicability = (
                    ChargeCodeApplicability.ORIGIN.value
                    if route.sequence < primary_route.sequence
                    else ChargeCodeApplicability.DESTINATION.value
                )

            if not instance:
                continue

            details.append(ResponseCheckoutRouteDetails.model_validate({
                "origin_location": instance.origin_location,
                "destination_location": instance.destination_location,
                "service_type": ServiceType(stype_val),
                "origin_services": [
                    ServiceType(pr.service_type) for pr in point_routes
                    if pr.origin_location_id == route.origin_location_id
                ],
                "destination_services": [
                    ServiceType(pr.service_type) for pr in point_routes
                    if pr.origin_location_id == route.destination_location_id
                ],
                "applicability": applicability,
            }))

        return details

    async def _process_services(self, data: Iterable[Any], model_cls: Type[T], target_curr: str = "USD") -> list[T]:
        objs = [model_cls.model_validate(s) for s in data]

        for obj in objs:
            charges = getattr(obj, "charges", [])
            for charge in charges:
                await charge.calculate_total_price(self.db_session)
                await charge.calculate_amount_in_currency(self.db_session, target_curr)
                await charge.per_unit_price_in_currency(self.db_session, target_curr)

        return objs
