from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_sea_fcl_freight_checkout import (
    CreateSeaFclFreightCheckout,
)
from app.services.checkouts.schemas.create_checkout import (
    CreateCheckoutRequest,
    CreateCheckoutResponse,
)


class CreateCheckout(AsyncBaseCommand):
    def __init__(self, request: Request, db_session: AsyncSession, request_dto: CreateCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.request = request

    async def execute(self) -> CreateCheckoutResponse:
        command = self._resolve_checkout_command()
        response = await command.run()

        return CreateCheckoutResponse(
            checkout_id=response.checkout_id,
            reference_id=response.reference_id,
            service_checkout_id=response.service_checkout_id
        )

    def _resolve_checkout_command(self):
        service_command_map = {
            ServiceType.SEA_FCL_FREIGHT: CreateSeaFclFreightCheckout,
        }

        command_cls = service_command_map.get(self.request_dto.primary_service)
        if not command_cls:
            raise AppValidationError(
                details={
                    "primary_service": f"Unsupported service type: {self.request_dto.primary_service}"
                }
            )

        return command_cls(db_session=self.db_session, request_dto=self.request_dto, request=self.request)
