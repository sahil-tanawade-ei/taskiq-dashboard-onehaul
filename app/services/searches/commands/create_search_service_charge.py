from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.repositories.search_service_charge_repository import (
    SearchServiceChargeRepository,
)
from app.services.searches.schemas.create_search_service_charge_schema import (
    CreateSearchServicesChargeRequest,
    CreateSearchServicesChargeResponse,
)


class CreateSearchServicesCharge(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSearchServicesChargeRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchServiceChargeRepository(db_session=db_session)

    async def execute(self) -> CreateSearchServicesChargeResponse:
        create_dto = CreateSearchServicesChargeRequest(**self.request_dto.to_dict())

        charge = await self.repo.create_charge(create_dto)

        return CreateSearchServicesChargeResponse.model_validate(charge)
