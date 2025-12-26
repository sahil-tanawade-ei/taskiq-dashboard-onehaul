from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.schemas.create_sea_fcl_freight_checkout import CreateSeaFCLFreightCheckoutRequest, \
    CreateSeaFclFreightCheckoutResponse


class CreateSeaFclFreightCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateSeaFCLFreightCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self) -> CreateSeaFclFreightCheckoutResponse:
        """
        1. from request dto , get rate card id
        2. using rate card id , fetch rate card details with requirement data, search data,
        and sea_fcl_freight_services
        3. in sea_fcl_freight_services , load related services : port_and_terminal_services ,
         document_and_admin_services ,haulage_freight_services
        4. and also from all the services load charges


        """


        pass
