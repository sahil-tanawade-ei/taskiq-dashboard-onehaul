from collections.abc import Sequence
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate import (
    CreateSeaFclFreightRate,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributes,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.bulk_create_sea_fcl_freight_rate import (
    BulkCreateSeaFclFreightRateRequest,
    BulkCreateSeaFclFreightRateResponse,
    BulkSeaFclFreightRateAttributes,
    BulkSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributesRequest,
    RequestSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateServiceRequest,
)


class BulkCreateSeaFclFreightRate(AsyncBaseCommand):
    def __init__(
            self, db_session: AsyncSession, request_dto: BulkCreateSeaFclFreightRateRequest
    ) -> None:
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> BulkCreateSeaFclFreightRateResponse:
        rate_detail = await self.rate_detail_repo.find_by_id(self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        csv_row_rate_id_mappings = {

        }
        for bulk_rate_dto in self.request_dto.sea_fcl_freight_rates:
            response = await self._create_sea_fcl_freight_rate(rate_detail, bulk_rate_dto)
            csv_row_rate_id_mappings[bulk_rate_dto.row_uniq_id] = response['sea_fcl_freight_rate_id']

        return BulkCreateSeaFclFreightRateResponse.model_validate(
            {"rate_detail_id": self.request_dto.rate_detail_id, "csv_row_rate_id_mappings": csv_row_rate_id_mappings}
        )

    async def _create_sea_fcl_freight_rate(
            self, rate_detail: Any, bulk_rate_dto: BulkSeaFclFreightRateAttributes,
    ) -> dict:

        bulk_rate_dto.rate_detail_id = rate_detail.id
        bulk_rate_dto.with_services = False
        rate_error = None
        sea_fcl_freight_rate_id = None
        try:
            create_rate_dto = CreateSeaFreightRateRequest.model_validate(bulk_rate_dto)

            rate_command = CreateSeaFclFreightRate(
                request_dto=create_rate_dto, db_session=self.db_session, commit_transaction=False
            )

            sea_fcl_freight_rate = await rate_command.run()

            sea_fcl_freight_rate_id = sea_fcl_freight_rate.id

            services = await self._create_sea_fcl_freight_rate_services(
                bulk_rate_dto.services, sea_fcl_freight_rate.id, sea_fcl_freight_rate.current_version_id
            )

            await self._create_sea_fcl_freight_rate_attributes(bulk_rate_dto, sea_fcl_freight_rate.id, services)
        except Exception as e:
            rate_error = str(e)

        return {'sea_fcl_freight_rate_id': sea_fcl_freight_rate_id, "rate_error": rate_error}

    async def _create_sea_fcl_freight_rate_services(
            self, services: list[BulkSeaFclFreightRateService], rate_id: int, version_id: int
    ) -> list[RequestSeaFclFreightRateService]:
        created: list[RequestSeaFclFreightRateService] = []

        for service in services:
            service_dto = CreateSeaFclFreightRateServiceRequest(
                sea_fcl_freight_rate_id=rate_id,
                sea_fcl_freight_rate_version_id=version_id,
                service_type=service.service_type,
                applicability=service.applicability,
                transportation_leg=service.transportation_leg,
                transportation_mode=service.transportation_mode,
            )

            created_service = await CreateSeaFclFreightRateService(
                request_dto=service_dto, db_session=self.db_session
            ).run()

            created.append(
                RequestSeaFclFreightRateService.model_validate(
                    {**service.model_dump(), "id": created_service.id}
                )
            )

        return created

    async def _create_sea_fcl_freight_rate_attributes(
            self,
            bulk_rate_dto: BulkSeaFclFreightRateAttributes,
            rate_id: int,
            services: Sequence[RequestSeaFclFreightRateService],
    ) -> None:

        create_dto = CreateSeaFclFreightRateAttributesRequest(
            sea_fcl_freight_rate_id=rate_id,
            validity_start_date=bulk_rate_dto.validity_start_date,
            validity_end_date=bulk_rate_dto.validity_end_date,
            validity_basis=bulk_rate_dto.validity_basis,
            services=list(services),
            origin_free_days=bulk_rate_dto.origin_free_days,
            destination_free_days=bulk_rate_dto.destination_free_days,
            origin_storage_free_days=bulk_rate_dto.origin_storage_free_days,
            destination_storage_free_days=bulk_rate_dto.destination_storage_free_days,
            current_tenant_id=bulk_rate_dto.current_tenant.id
        )

        await CreateSeaFclFreightRateAttributes(
            request_dto=create_dto,
            db_session=self.db_session,
        ).run()
