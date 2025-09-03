from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.commands.find_or_create_tenant_location import FindOrCreateTenantLocation
from app.services.locations.schemas.find_or_create_location import FindOrCreateLocationRequestDto
from app.services.rms.repositories.rate_one_assist_detail_repository import (
    RateOneAssistDetailRepository,
)
from app.services.rms.schemas.create_rate_one_assist_detail import (
    CreateRateOneAssistDetailRequest,
    CreateRateOneAssistDetailResponse,
)
from app.services.rms.schemas.rate_one_assist_detail import RateOneAssistDetailCreate


class CreateRateOneAssistDetail(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CreateRateOneAssistDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.current_tenant = request.state.current_tenant
        self.one_assist_repo = RateOneAssistDetailRepository(db_session=db_session)

    async def execute(self) -> CreateRateOneAssistDetailResponse:
        create_dto = await self._find_create_dto()

        rate_one_assist_detail = await self.one_assist_repo.create_rate_one_assist_detail(create_dto)

        return CreateRateOneAssistDetailResponse.model_validate(rate_one_assist_detail)

    async def _find_create_dto(self) -> CreateRateOneAssistDetailRequest:
        dto = self.request_dto
        country_ids = list(filter(None, [dto.origin_country_id, dto.destination_country_id]))

        find_location_dto = FindOrCreateLocationRequestDto.model_validate(
            {'tenant_id': self.current_tenant.id, 'utility_location_ids': country_ids}
        )

        tenant_location_mapping = await FindOrCreateTenantLocation(
            request_dto=find_location_dto, db_session=self.db_session
        ).run()

        mapping_dict = {
            item.utility_location_id: item.tenant_location_id
            for item in tenant_location_mapping.locations
        }

        updated_data = self.request_dto.to_dict(mode='python')

        for field in country_ids:
            utility_location_id = updated_data.get(field)
            if utility_location_id is not None and utility_location_id in mapping_dict:
                updated_data[field] = mapping_dict[utility_location_id]

        return CreateRateOneAssistDetailRequest.model_validate(updated_data)
