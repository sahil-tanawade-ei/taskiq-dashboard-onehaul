from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.haulage_fcl_freight.repositories.search_haulage_fcl_freight_service_repository import (
    SearchHaulageFclFreightServiceRepository,
)
from app.services.searches.haulage_fcl_freight.schemas.update_search_haulage_fcl_freight_service_schema import (
    UpdateSearchHaulageFclFreightServiceRequest,
    UpdateSearchHaulageFclFreightServiceResponse,
)


class UpdateSearchHaulageFclFreightService(AsyncBaseCommand):

    def __init__(self, request_dto: UpdateSearchHaulageFclFreightServiceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchHaulageFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchHaulageFclFreightServiceResponse:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = UpdateSearchHaulageFclFreightServiceRequest.model_validate(update_payload)

        service = await self.repo.update_service(update_dto.id, update_dto)

        return UpdateSearchHaulageFclFreightServiceResponse.model_validate(service)

