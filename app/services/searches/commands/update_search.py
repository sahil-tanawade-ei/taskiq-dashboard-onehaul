from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.repositories.search_repository import SearchRepository
from app.services.searches.schemas.create_search_schema import CreateSearchResponse
from app.services.searches.schemas.search_schema import SearchUpdate
from app.services.searches.schemas.update_search import UpdateSearchRequest


class UpdateSearch(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateSearchRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.search_repo = SearchRepository(db_session=db_session)

    async def execute(self) -> CreateSearchResponse:
        search_update_dto = SearchUpdate.model_validate(self.request_dto.to_dict())

        search = await self.search_repo.update_search(self.request_dto.id, search_update_dto)

        return CreateSearchResponse.model_validate(search.to_dict())
