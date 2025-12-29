from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService
from app.services.checkouts.models.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightService,
)
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightServiceCreate
from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckoutRequest,
    GetSeaFclFreightCheckoutResponse,
    ResponseContainer,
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
                selectinload(CheckoutSeaFclFreightService.charges),
                selectinload(CheckoutSeaFclFreightService.haulage_freight_services)
                .selectinload(CheckoutSeaFclFreightService.haulage_freight_services.charges),
                selectinload(CheckoutSeaFclFreightService.document_and_admin_services)
                .selectinload(CheckoutSeaFclFreightService.document_and_admin_services.charges),
                selectinload(CheckoutSeaFclFreightService.port_and_terminal_services)
                .selectinload(CheckoutSeaFclFreightService.port_and_terminal_services.charges)
            )
        )

        result = await self.checkout_fcl_repo.execute_query(query)
        if not result:
            return None

        checkout_fcl = result[0]

        return GetSeaFclFreightCheckoutResponse.model_validate(
            {
                "origin_port": checkout_fcl.origin_location,
                "destination_port": checkout_fcl.destination_location,
                "containers": self._build_containers(result),
                "commodity": checkout_fcl.commodity,
                "operator": checkout_fcl.operator,
                "cargo_weight": checkout_fcl.cargo_weight,
                "movement_type": checkout_fcl.movement_type,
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
