from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminService,
)
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightService,
)
from app.services.checkouts.models.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalService,
)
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
    ResponseContainer,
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
                selectinload(CheckoutSeaFclFreightService.haulage_fcl_freight_services)
                .selectinload(CheckoutHaulageFclFreightService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.document_and_admin_services)
                .selectinload(CheckoutDocumentAndAdminService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),

                selectinload(CheckoutSeaFclFreightService.port_and_terminal_services)
                .selectinload(CheckoutPortAndTerminalService.charges)
                .selectinload(CheckoutServiceCharge.charge_detail),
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
                "routes": await self._get_routes_details(),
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

    async def _get_routes_details(self) -> list[dict]:
        # Placeholder for future implementation
        return []
