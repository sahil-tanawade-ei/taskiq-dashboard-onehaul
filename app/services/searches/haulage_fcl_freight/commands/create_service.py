from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.haulage_fcl_freight.repositories.search_haulage_fcl_freight_service_repository import (
    SearchHaulageFclFreightServiceRepository,
)
from app.services.searches.haulage_fcl_freight.schemas.create_search_haulage_fcl_freight_service_schema import (
    CreateSearchHaulageFreightServiceRequest,
    CreateSearchHaulageFreightServiceResponse,
)


class CreateSearchHaulageFreightService(AsyncBaseCommand):
    """Command to create a SearchHaulageFreightService."""

    def __init__(self, request_dto: CreateSearchHaulageFreightServiceRequest | Mapping, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchHaulageFclFreightServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSearchHaulageFreightServiceResponse:
        create_dto = CreateSearchHaulageFreightServiceRequest(**self.request_dto.to_dict())

        svc = await self.repo.create_service(create_dto)

        return CreateSearchHaulageFreightServiceResponse.model_validate(svc)

