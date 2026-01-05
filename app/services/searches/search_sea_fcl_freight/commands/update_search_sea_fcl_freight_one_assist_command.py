from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_one_assist_repository import (
    SearchSeaFclFreightOneAssistRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_one_assist import \
    SearchSeaFclFreightOneAssistUpdate
from app.services.searches.search_sea_fcl_freight.schemas.update_search_sea_fcl_freight_one_assist_schema import (
    UpdateSearchSeaFclFreightOneAssistRequest,
    UpdateSearchSeaFclFreightOneAssistResponse,
)


class UpdateSearchSeaFclFreightOneAssistCommand(AsyncBaseCommand):
    def __init__(
            self,
            request_dto: UpdateSearchSeaFclFreightOneAssistRequest,
            db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.one_assist_repo = SearchSeaFclFreightOneAssistRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchSeaFclFreightOneAssistResponse:
        dto = SearchSeaFclFreightOneAssistUpdate(**self.request_dto.to_dict())

        one_assist = await self.one_assist_repo.update_search_sea_fcl_freight_one_assist(
            dto=dto
        )
        return UpdateSearchSeaFclFreightOneAssistResponse.model_validate(one_assist)
