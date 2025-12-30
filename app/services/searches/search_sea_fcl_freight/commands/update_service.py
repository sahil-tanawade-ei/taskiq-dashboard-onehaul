from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_service_repository import (
    SearchSeaFclFreightServiceRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.update_search_sea_fcl_freight_service_schema import (
    UpdateSearchSeaFclFreightServiceRequest,
    UpdateSearchSeaFclFreightServiceResponse,
)


class UpdateSearchSeaFclFreightService(AsyncBaseCommand):

    def __init__(self, request_dto: UpdateSearchSeaFclFreightServiceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchSeaFclFreightServiceResponse:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = UpdateSearchSeaFclFreightServiceRequest.model_validate(update_payload)

        # repo expects the update DTO to contain the id field
        service = await self.repo.update_service(update_dto)

        return UpdateSearchSeaFclFreightServiceResponse.model_validate(service)

