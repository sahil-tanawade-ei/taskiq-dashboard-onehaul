from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.schemas.create_rate_service_and_charges_schema import (
    CreateRateServiceAndChargesRequest,
)


class CreateRateServiceAndCharges(AsyncBaseCommand):
    def __init__(self, request_dto: CreateRateServiceAndChargesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self):
        rates = self.request_dto.rates or []

