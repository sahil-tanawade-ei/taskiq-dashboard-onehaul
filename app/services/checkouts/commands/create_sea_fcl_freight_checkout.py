from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.schemas.create_sea_fcl_freight_checkout import CreateSeaFCLFreightCheckoutRequest, \
    CreateSeaFclFreightCheckoutResponse


class CreateSeaFclFreightCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateSeaFCLFreightCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self) -> CreateSeaFclFreightCheckoutResponse:
        pass
