from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_checkout_service_charge import (
    CreateCheckoutServiceCharge,
)
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightServiceCreate,
)
from app.services.checkouts.schemas.create_checkout_sea_fcl_freight_service import (
    CreateCheckoutSeaFclFreightServiceRequest,
    CreateCheckoutSeaFclFreightServiceResponse,
)


class CreateCheckoutSeaFclFreightService(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateCheckoutSeaFclFreightServiceRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_fcl_repo = CheckoutSeaFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> CreateCheckoutSeaFclFreightServiceResponse:
        create_dto = CheckoutSeaFclFreightServiceCreate.model_validate(self.request_dto)

        created_service = await self.checkout_fcl_repo.create(create_dto=create_dto)

        for charge_dto in self.request_dto.charges:
            charge_dto.service_id = created_service.id
            charge_dto.service_type = ServiceType.SEA_FCL_FREIGHT.value
            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=charge_dto).run()

        return CreateCheckoutSeaFclFreightServiceResponse(
            id=created_service.id
        )
