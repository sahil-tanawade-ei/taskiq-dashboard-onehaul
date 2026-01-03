from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_checkout_service_charge import (
    CreateCheckoutServiceCharge,
)
from app.services.checkouts.repositories.checkout_port_and_terminal_service_repository import (
    CheckoutPortAndTerminalServiceRepository,
)
from app.services.checkouts.schemas.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalServiceCreate,
)
from app.services.checkouts.schemas.create_checkout_port_and_terminal_service import (
    CreateCheckoutPortAndTerminalServiceRequest,
    CreateCheckoutPortAndTerminalServiceResponse,
)


class CreateCheckoutPortAndTerminalService(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateCheckoutPortAndTerminalServiceRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_port_and_terminal_repo = CheckoutPortAndTerminalServiceRepository(db_session=db_session)

    async def execute(self) -> CreateCheckoutPortAndTerminalServiceResponse:
        create_dto = CheckoutPortAndTerminalServiceCreate.model_validate(self.request_dto)

        created_service = await self.checkout_port_and_terminal_repo.create(create_dto=create_dto)

        for charge_dto in self.request_dto.charges:
            charge_dto.service_id = created_service.id
            charge_dto.service_type = ServiceType.PORT_AND_TERMINAL.value
            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=charge_dto).run()

        return CreateCheckoutPortAndTerminalServiceResponse(
            id=created_service.id
        )
