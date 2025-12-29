from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import FiltersConfigRequest, \
    FiltersConfigResponse


class FiltersConfig(AsyncBaseCommand):
    def __init__(self, request_dto: FiltersConfigRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> FiltersConfigResponse:
        pass