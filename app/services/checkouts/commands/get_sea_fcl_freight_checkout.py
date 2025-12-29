from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState, CheckoutRouteServiceScope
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
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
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
                selectinload(CheckoutSeaFclFreightService.haulage_freight_services)
                .selectinload(CheckoutHaulageFclFreightService.origin_location),
                selectinload(CheckoutSeaFclFreightService.haulage_freight_services)
                .selectinload(CheckoutHaulageFclFreightService.destination_location),
                selectinload(CheckoutSeaFclFreightService.haulage_freight_services)
                .selectinload(CheckoutHaulageFclFreightService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),
                selectinload(CheckoutSeaFclFreightService.document_and_admin_services)
                .selectinload(CheckoutDocumentAndAdminService.location),
                selectinload(CheckoutSeaFclFreightService.document_and_admin_services)
                .selectinload(CheckoutDocumentAndAdminService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),
                selectinload(CheckoutSeaFclFreightService.port_and_terminal_services)
                .selectinload(CheckoutPortAndTerminalService.location),
                selectinload(CheckoutSeaFclFreightService.port_and_terminal_services)
                .selectinload(CheckoutPortAndTerminalService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),
                selectinload(CheckoutSeaFclFreightService.checkout)
                .selectinload(Checkout.routes),
            )
        )

        result = await self.checkout_fcl_repo.execute_query(query)

        if not result:
            return None

        primary_service = result[0]

        return GetSeaFclFreightCheckoutResponse.model_validate(
            {
                "origin_port": primary_service.origin_location,
                "destination_port": primary_service.destination_location,
                "containers": self._build_containers(result),
                "commodity": primary_service.commodity,
                "operator": primary_service.operator,
                "cargo_weight": primary_service.cargo_weight,
                "movement_type": primary_service.movement_type,
                "primary_services": result,
                "routes": await self._get_routes_details(primary_service.checkout.routes, primary_service),
                "additional_services": {
                    "haulage_freight_services": [
                        CheckoutHaulageFclFreightServiceWithChargesRead.model_validate(service)
                        for item in result
                        for service in item.haulage_freight_services
                    ],
                    "port_and_terminal_services": [
                        CheckoutPortAndTerminalServiceWithChargesRead.model_validate(service)
                        for item in result
                        for service in item.port_and_terminal_services
                    ],
                    "document_and_admin_services": [
                        CheckoutDocumentAndAdminServiceWithChargesRead.model_validate(service)
                        for item in result
                        for service in item.document_and_admin_services
                    ],
                }
            }
        )

    @staticmethod
    def _build_containers(items) -> list[ResponseContainer]:
        return [
            ResponseContainer(
                container_type=item.container_type,
                container_size=item.container_size,
                container_count=item.container_count,
            )
            for item in items
        ]

    @staticmethod
    async def _get_routes_details(routes: list[CheckoutRoute], primary_service: CheckoutSeaFclFreightService) -> \
            list[ResponseCheckoutRouteDetails]:
        route_details = []

        primary_service_route = next(
            (route for route in routes if
             route.service_id == primary_service.id and route.service_type == ServiceType.SEA_FCL_FREIGHT.value),
            None,
        )

        if not primary_service_route:
            return []

        primary_service_route_sequence = primary_service_route.sequence

        additional_service_routes = [
            route for route in routes
            if route.primary_service_id == primary_service.id
        ]

        route_service_routes = [
            route for route in additional_service_routes
            if route.service_scope == CheckoutRouteServiceScope.ROUTE.value
        ]

        point_service_routes = [
            route for route in additional_service_routes
            if route.service_scope == CheckoutRouteServiceScope.POINT.value
        ]

        all_relevant_routes = [primary_service_route] + route_service_routes
        all_relevant_routes.sort(key=lambda r: r.sequence)

        for route in all_relevant_routes:
            service_type_val = route.service_type

            if service_type_val == ServiceType.SEA_FCL_FREIGHT.value:
                current_instance = primary_service
                applicability = None
            else:
                services_list = []

                if service_type_val == ServiceType.HAULAGE_FREIGHT.value:
                    services_list = primary_service.haulage_freight_services
                elif service_type_val == ServiceType.PORT_AND_TERMINAL.value:
                    services_list = primary_service.port_and_terminal_services
                elif service_type_val == ServiceType.DOCUMENTS_AND_ADMIN.value:
                    services_list = primary_service.document_and_admin_services

                current_instance = next(
                    (s for s in services_list if s.id == route.service_id),
                    None
                )

                if route.sequence < primary_service_route_sequence:
                    applicability = ChargeCodeApplicability.ORIGIN.value
                else:
                    applicability = ChargeCodeApplicability.DESTINATION.value

            if not current_instance:
                continue

            origin_services = [
                ServiceType(ps.service_type) for ps in point_service_routes
                if ps.origin_location_id == route.origin_location_id
            ]

            destination_services = [
                ServiceType(ps.service_type) for ps in point_service_routes
                if ps.origin_location_id == route.destination_location_id
            ]

            route_details.append(
                ResponseCheckoutRouteDetails.model_validate({
                    "origin_location": current_instance.origin_location,
                    "destination_location": current_instance.destination_location,
                    "service_type": ServiceType(route.service_type),
                    "origin_services": origin_services,
                    "destination_services": destination_services,
                    "applicability": applicability,
                })
            )

        return route_details
