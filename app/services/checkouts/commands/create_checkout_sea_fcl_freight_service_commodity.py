from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_commodity_repository import (
    CheckoutSeaFclFreightServiceCommodityRepository,
)
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodityCreate,
    CheckoutSeaFclFreightServiceCommodityRead,
)


class CreateCheckoutSeaFclFreightServiceCommodity(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CheckoutSeaFclFreightServiceCommodityCreate) -> None:
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.repo = CheckoutSeaFclFreightServiceCommodityRepository(db_session=db_session)

    async def execute(self) -> CheckoutSeaFclFreightServiceCommodityRead:
        return await self.repo.create(create_dto=self.request_dto)
