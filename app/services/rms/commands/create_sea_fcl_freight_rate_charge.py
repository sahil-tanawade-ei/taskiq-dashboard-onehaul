from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.sea_fcl_freight_rate_charge_repository import SeaFclFreightRateChargeRepository
from app.services.rms.schemas.create_sea_fcl_freight_rate_charge import CreateSeaFclFreightRateChargeRequest
from app.services.rms.schemas.sea_fcl_freight_rate_charge import SeaFclFreightRateChargeCreate


class CreateSeaFclFreightRateCharge(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSeaFclFreightRateChargeRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_charge_repo = SeaFclFreightRateChargeRepository(db_session=db_session)

    async def execute(self):
        create_dto = SeaFclFreightRateChargeCreate.model_validate(self.request_dto)

        return await self.rate_charge_repo.create(create_dto=create_dto)
