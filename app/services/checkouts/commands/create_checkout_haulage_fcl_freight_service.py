from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_checkout_service_charge import (
    CreateCheckoutServiceCharge,
)
from app.services.checkouts.repositories.checkout_haulage_fcl_freight_service_repository import (
    CheckoutHaulageFclFreightServiceRepository,
)
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightServiceCreate,
)
from app.services.checkouts.schemas.create_checkout_haulage_fcl_freight_service import (
    CreateCheckoutHaulageFclFreightServiceRequest,
    CreateCheckoutHaulageFclFreightServiceResponse,
)


class CreateCheckoutHaulageFclFreightService(AsyncBaseCommand):
    def __init__(
            self,
            db_session: AsyncSession,
            request_dto: CreateCheckoutHaulageFclFreightServiceRequest
    ):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_haulage_fcl_repo = CheckoutHaulageFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> CreateCheckoutHaulageFclFreightServiceResponse:
        create_dto = CheckoutHaulageFclFreightServiceCreate.model_validate(self.request_dto)

        created_service = await self.checkout_haulage_fcl_repo.create(create_dto=create_dto)

        for charge_dto in self.request_dto.charges:
            charge_dto.service_id = created_service.id
            charge_dto.service_type = ServiceType.HAULAGE_FREIGHT.value
            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=charge_dto).run()

        return CreateCheckoutHaulageFclFreightServiceResponse(
            id=created_service.id
        )
