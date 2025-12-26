from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_one_assist_repository import (
    SearchSeaFclFreightOneAssistRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_one_assist_schema import (
    CreateSearchSeaFclFreightOneAssistRequest,
    CreateSearchSeaFclFreightOneAssistResponse,
)


class CreateSearchSeaFclFreightOneAssistCommand(AsyncBaseCommand):
    def __init__(
        self,
        request: Request,
        request_dto: CreateSearchSeaFclFreightOneAssistRequest,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.current_tenant = request.state.current_tenant
        self.one_assist_repo = SearchSeaFclFreightOneAssistRepository(db_session=db_session)

    async def execute(self) -> CreateSearchSeaFclFreightOneAssistResponse:
        one_assist = await self.one_assist_repo.create_search_sea_fcl_freight_one_assist(
            self.request_dto
        )
        return CreateSearchSeaFclFreightOneAssistResponse.model_validate(one_assist)
