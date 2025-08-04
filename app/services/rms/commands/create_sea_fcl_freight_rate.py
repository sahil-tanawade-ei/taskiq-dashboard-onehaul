from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.commands.find_or_create_tenant_location import (
    FindOrCreateTenantLocation,
)
from app.services.locations.schemas.find_or_create_location import FindOrCreateLocationRequestDto
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
    CreateSeaFreightRateResponse,
)
from app.services.rms.schemas.sea_fcl_freight_rate import SeaFclFreightRateCreate


class CreateSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CreateSeaFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request = request
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> CreateSeaFreightRateResponse:
        rate_detail = await self.rate_detail_repo.find_by('id', self.request_dto.rate_detail_id)

        if rate_detail is None:
            raise AppValidationError(f"Rate detail with id {self.request_dto.rate_detail_id} does not exist.")

        create_dto = await self._get_create_dto()

        sea_fcl_freight_rate = await self.sea_fcl_freight_rate_repo.create_sea_fcl_freight(create_dto)

        return CreateSeaFreightRateResponse.model_validate(sea_fcl_freight_rate)

    async def _get_create_dto(self) -> SeaFclFreightRateCreate:
        location_fields = {
            'origin_location_id', 'destination_location_id',
            'pol_location_id1', 'pol_location_id2',
            'pod_location_id1', 'pod_location_id2',
            'movement_via_location_id'
        }

        locations = self.request_dto.to_dict(include=location_fields)
        utility_location_ids = list(filter(None, locations.values()))

        current_tenant = self.request.state.current_tenant

        find_location_dto = FindOrCreateLocationRequestDto.model_validate({
            'tenant_id': current_tenant.id,
            'utility_location_ids': utility_location_ids
        })

        tenant_location_mapping = await FindOrCreateTenantLocation(
            request_dto=find_location_dto,
            db_session=self.db_session
        ).run()


        mapping_dict = {
            item.utility_location_id: item.tenant_location_id
            for item in tenant_location_mapping.locations
        }

        updated_data = self.request_dto.to_dict()

        for field in location_fields:
            utility_location_id = updated_data.get(field)
            if utility_location_id is not None and utility_location_id in mapping_dict:
                updated_data[field] = mapping_dict[utility_location_id]

        return SeaFclFreightRateCreate.model_validate(updated_data)

