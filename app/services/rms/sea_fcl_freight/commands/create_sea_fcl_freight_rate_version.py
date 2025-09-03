from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_version_repository import (
    SeaFclFreightRateVersionRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_version import (
    CreateSeaFclFreightRateVersionRequest,
    CreateSeaFclFreightRateVersionResponse,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionCreate,
)


class CreateSeaFclFreightRateVersion(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSeaFclFreightRateVersionRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_version_repo = SeaFclFreightRateVersionRepository(db_session=db_session)

    async def execute(self) -> CreateSeaFclFreightRateVersionResponse:
        create_dto = SeaFclFreightRateVersionCreate.model_validate(self.request_dto)
        create_dto.version_number = self.request_dto.version

        sea_fcl_freight_rate_version = await self.sea_fcl_freight_rate_version_repo.create_fcl_freight_rate_version(
            create_dto=create_dto
        )

        return CreateSeaFclFreightRateVersionResponse.model_validate(sea_fcl_freight_rate_version)
