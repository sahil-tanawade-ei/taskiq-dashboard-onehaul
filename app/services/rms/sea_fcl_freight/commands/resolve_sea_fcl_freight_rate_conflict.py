from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.resolve_sea_fcl_freight_rate_conflict import (
    ResolveSeaFclFreightRateConflictRequest,
    ResolveSeaFclFreightRateConflictResponse,
)


class ResolveSeaFclFreightRateConflict(AsyncBaseCommand):
    def __init__(self, request_dto: ResolveSeaFclFreightRateConflictRequest, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.fcl_freight_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> ResolveSeaFclFreightRateConflictResponse:
        """
        1. find sea fcl freight rate  and  conflicted rate by id
        2. using current rate version check for validities overlap
        3.
        4. case 1 - sea fcl freight rate  - validity - 1 - 20
           and conflicted rate - validity - 15 - 25
           if accepted rate id is 1 then update sea fcl freight rate validity to 1 - 14
           if accepted rate id is 2 then update conflicted rate validity to 15 - 25

        """
        pass
