from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate import (
    CreateSeaFclFreightRate,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributes,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributesRequest,
)
from app.services.rms.sea_fcl_freight.schemas.duplicate_sea_fcl_freight_rate import (
    DuplicateSeaFclFreightRateRequest,
    DuplicateSeaFclFreightRateResponse,
)


class DuplicateSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: DuplicateSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.request = request
        self.repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> DuplicateSeaFclFreightRateResponse:
        freight_rate = await self._get_existing_freight_rate()

        if not freight_rate:
            raise AppValidationError(details={"errors": "Sea FCL Freight Rate not found"})

        new_freight_rate = await self._duplicate_freight_rate(freight_rate)

        await self._duplicate_freight_rate_attributes(freight_rate, new_freight_rate.id)

        return DuplicateSeaFclFreightRateResponse.model_validate(
            {"new_sea_fcl_freight_rate_id": new_freight_rate.id}
        )

    async def _get_existing_freight_rate(self) -> SeaFclFreightRate | None:
        query = (
            select(SeaFclFreightRate)
            .options(
                selectinload(SeaFclFreightRate.current_rate_version)
                .selectinload(SeaFclFreightRateVersion.services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges)
            )
            .where(SeaFclFreightRate.id == self.request_dto.sea_fcl_freight_rate_id)
        )
        results = await self.repo.execute_query(query)
        return results[0] if results else None

    async def _duplicate_freight_rate(self, freight_rate: SeaFclFreightRate) -> SeaFclFreightRate:
        create_dto = CreateSeaFreightRateRequest.model_validate(freight_rate)
        command = CreateSeaFclFreightRate(request=self.request, request_dto=create_dto, db_session=self.db_session)
        return await command.run()

    async def _duplicate_freight_rate_attributes(self, freight_rate: SeaFclFreightRate, new_rate_id: int) -> None:
        version = freight_rate.current_rate_version

        create_attrs_dto = CreateSeaFclFreightRateAttributesRequest.model_validate({
            "sea_fcl_freight_rate_id": new_rate_id,
            "validity_start_date": self.request_dto.validity_start_date,
            "validity_end_date": self.request_dto.validity_end_date,
            "validity_basis": version.validity_basis,
            "services": self._map_services(version.services),
            "origin_free_days": version.origin_free_days,
            "destination_free_days": version.destination_free_days,
            "origin_storage_free_days": version.origin_storage_free_days,
            "destination_storage_free_days": version.destination_storage_free_days,
        })

        command = CreateSeaFclFreightRateAttributes(request_dto=create_attrs_dto, db_session=self.db_session)

        await command.run()

    def _map_services(self, services: list[SeaFclFreightRateService] | None) -> list[dict] | None:
        if not services:
            return None
        return [
            {
                "id": service.id,
                "payment_term": service.payment_term,
                "rate_source_id": service.rate_source_id,
                "rate_source_type": service.rate_source_type,
                "charges": self._map_charges(service.sea_fcl_freight_rate_charges)
            }
            for service in services
        ]

    @staticmethod
    def _map_charges(charges) -> list[dict] | None:
        if not charges:
            return None
        return [
            {
                "charge_code_id": charge.charge_code_id,
                "currency": charge.currency,
                "unit": charge.unit,
                "value": charge.value,
                "included_charge_ids": charge.included_charge_ids
            }
            for charge in charges
        ]
