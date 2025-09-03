from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import SeaFclFreightRateServiceApplicableAt
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_charge import (
    CreateSeaFclFreightRateCharge,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_version import (
    CreateSeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_service_repository import (
    SeaFclFreightRateServiceRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_version_repository import (
    SeaFclFreightRateVersionRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_charge import (
    CreateSeaFclFreightRateChargeRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateServiceRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_version import (
    CreateSeaFclFreightRateVersionRequest,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceUpdate,
)
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate_attributes import (
    UpdateSeaFclFreightRateAttributesRequest,
    UpdateSeaFclFreightRateAttributesResponse,
)


class UpdateSeaFclFreightRateAttributes(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateSeaFclFreightRateAttributesRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.fcl_freight_rate_version_repo = SeaFclFreightRateVersionRepository(db_session=db_session)
        self.fcl_freight_rate_service_repo = SeaFclFreightRateServiceRepository(db_session=db_session)

    async def execute(self) -> UpdateSeaFclFreightRateAttributesResponse:
        fcl_freight_rate = await self.fcl_freight_rate_repo.find_by(
            'id', self.request_dto.sea_fcl_freight_rate_id
        )

        if not fcl_freight_rate:
            raise AppValidationError(details={"error": "invalid sea fcl freight rate id"})

        current_rate_version = await self.fcl_freight_rate_version_repo.find_by(
            'id', fcl_freight_rate.current_version_id
        )

        if not current_rate_version:
            raise AppValidationError(details={"error": "invalid current rate version id"})

        new_rate_version_id = await self._create_rate_version(current_rate_version)

        await self.fcl_freight_rate_repo.update_current_version_id(
            sea_fcl_freight_rate_id=fcl_freight_rate.id,
            version_id=new_rate_version_id
        )

        await self._update_rate_services(new_rate_version_id)

        return UpdateSeaFclFreightRateAttributesResponse(
            sea_fcl_freight_rate_id=self.request_dto.sea_fcl_freight_rate_id
        )

    async def _create_rate_version(self, current_rate_version) -> int:
        version_number = round(current_rate_version.version_number + 0.1, 1)

        create_dto = CreateSeaFclFreightRateVersionRequest.model_validate(
            {**self.request_dto.to_dict(mode='python'), "version": version_number}
        )

        response = await CreateSeaFclFreightRateVersion(request_dto=create_dto, db_session=self.db_session).run()

        return response.id

    async def _create_sea_fcl_freight_rate_services(self, freight_rate, rate_version):
        services = ['origin_sea_fcl_local', 'destination_sea_fcl_local', 'sea_fcl_freight']

        for service in services:
            if service == 'sea_fcl_freight':
                service_type = service
                applicable_at = SeaFclFreightRateServiceApplicableAt.NOT_SPECIFIED.value
            else:
                try:
                    applicable_at, service_type = str(service).split('_', maxsplit=1)
                except ValueError:
                    raise AppValidationError(f"Invalid service format: {service}")

            service_dto = CreateSeaFclFreightRateServiceRequest.model_validate({
                'sea_fcl_freight_rate_id': freight_rate.id,
                'sea_fcl_freight_rate_version_id': rate_version.id,
                'service_type': service_type,
                'applicable_at': applicable_at
            })

            await CreateSeaFclFreightRateService(request_dto=service_dto, db_session=self.db_session).run()

    async def _update_rate_services(self, version_id: int):
        for service in self.request_dto.services:
            update_dto = SeaFclFreightRateServiceUpdate.model_validate(service)
            update_dto.sea_fcl_freight_rate_version_id = version_id
            await self.fcl_freight_rate_service_repo.update_fcl_freight_rate_service(update_dto=update_dto)
            await self._create_or_update_rate_service_charges(service_dto=service)

    async def _create_or_update_rate_service_charges(self, service_dto):
        for charge in service_dto.charges:
            create_dto = CreateSeaFclFreightRateChargeRequest.model_validate(
                {
                    **charge.to_dict(),
                    'sea_fcl_freight_rate_service_id': service_dto.id,
                    'sea_fcl_freight_rate_id': self.request_dto.sea_fcl_freight_rate_id
                }
            )

            await CreateSeaFclFreightRateCharge(request_dto=create_dto, db_session=self.db_session).run()
