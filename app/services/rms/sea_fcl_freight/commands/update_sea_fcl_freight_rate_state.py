from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import SeaFclFreightRateRepository
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateUpdate, \
    SeaFclFreightRateUpdateState
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate_state_schema import \
    UpdateSeaFclFreightRateStateRequest, UpdateSeaFclFreightRateStateResponse
from app.extensions.base_command import BaseCommand


class UpdateSeaFclFreightRateState(BaseCommand):
    def __init__(self, request_dto: UpdateSeaFclFreightRateStateRequest, db_session):
        self.request_dto = request_dto
        self.db_session = db_session
        self.fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session)

    async def execute(self) -> UpdateSeaFclFreightRateStateResponse:

        update_dto = SeaFclFreightRateUpdateState(id = self.request_dto.id, state=self.request_dto.state)

        sea_fcl_freight_rate = await self.fcl_freight_rate_repo.update_sea_fcl_freight_rate_state(
         update_dto=update_dto
        )

        await self.db_session.commit()
        return UpdateSeaFclFreightRateStateResponse(id=sea_fcl_freight_rate.id)
