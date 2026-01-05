from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateAdditionMode, SeaFclFreightRateServiceApplicableAt
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.commands.find_or_create_tenant_location import (
    FindOrCreateTenantLocation,
)
from app.services.locations.schemas.find_or_create_location import FindOrCreateLocationRequestDto
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_version import (
    CreateSeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate import (
    CreateSeaFreightRateRequest,
    CreateSeaFreightRateResponse,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_service import (
    CreateSeaFclFreightRateServiceRequest,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_version import (
    CreateSeaFclFreightRateVersionRequest,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateCreate


class CreateSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request_dto: CreateSeaFreightRateRequest, db_session: AsyncSession, commit_transaction=True):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.commit_transaction = commit_transaction

    async def execute(self) -> CreateSeaFreightRateResponse:
        rate_detail = await self.rate_detail_repo.find_by('id', self.request_dto.rate_detail_id)
        if rate_detail is None:
            raise AppValidationError(f"Rate detail with id {self.request_dto.rate_detail_id} does not exist.")


        create_dto = await self._get_create_dto()

        sea_fcl_freight_rate = await self.sea_fcl_freight_rate_repo.create_sea_fcl_freight(create_dto)

        rate_version = await self._create_rate_version(sea_fcl_freight_rate)

        sea_fcl_freight_rate = await self.sea_fcl_freight_rate_repo.update_current_version_id(
            sea_fcl_freight_rate.id, rate_version.id
        )

        if self.request_dto.with_services:
            await self._create_sea_fcl_freight_rate_services(sea_fcl_freight_rate, rate_version, rate_detail)

        if self.commit_transaction:
            await self.db_session.commit()

        return CreateSeaFreightRateResponse.model_validate(sea_fcl_freight_rate)

    async def _get_create_dto(self):
        location_fields = {
            'origin_location_id', 'destination_location_id', 'origin_leg1_location_id', 'origin_main_port_id',
            'destination_main_port_id', 'destination_leg1_location_id', 'movement_via_location_id'
        }

        locations = self.request_dto.to_dict(include=location_fields)
        utility_location_ids = list(filter(None, locations.values()))

        if self.request_dto.movement_via_location_ids:
            utility_location_ids = utility_location_ids + self.request_dto.movement_via_location_ids

        current_tenant = self.request_dto.current_tenant

        find_location_dto = FindOrCreateLocationRequestDto.model_validate(
            {'tenant_id': current_tenant.id, 'utility_location_ids': utility_location_ids}
        )

        tenant_location_mapping = await FindOrCreateTenantLocation(
            request_dto=find_location_dto, db_session=self.db_session
        ).run()

        mapping_dict = {
            item.utility_location_id: item.tenant_location_id
            for item in tenant_location_mapping.locations
        }

        updated_data = self.request_dto.to_dict()

        for field in location_fields:
            utility_location_id = updated_data.get(field)
            if utility_location_id is not None and utility_location_id in list(mapping_dict):
                updated_data[field] = mapping_dict[utility_location_id]

        if self.request_dto.movement_via_location_ids:
            updated_data['movement_via_location_ids'] = [mapping_dict[movement_via_location_id] for
                                                         movement_via_location_id in
                                                         self.request_dto.movement_via_location_ids]

        if self.request_dto.container_id and self.request_dto.container_type is None:
            from app.services.containers.repositories.tenant_container_repository import (
                TenantContainerRepository,
            )
            tenant_container_repo = TenantContainerRepository(db_session=self.db_session)
            container = await tenant_container_repo.find_by('id', self.request_dto.container_id)

            if container:
                updated_data['container_type'] = container.default_short_code

        return SeaFclFreightRateCreate.model_validate(updated_data)

    async def _create_sea_fcl_freight_rate_services(self, freight_rate, rate_version, rate_detail):

        services = [f"origin_{ServiceType.PORT_AND_TERMINAL.value}",
                    f"destination_{ServiceType.PORT_AND_TERMINAL.value}",
                    f"origin_{ServiceType.DOCUMENTS_AND_ADMIN.value}",
                    f"destination_{ServiceType.DOCUMENTS_AND_ADMIN.value}",
                    ServiceType.SEA_FCL_FREIGHT.value]

        for service in services:
            if service == 'sea_fcl_freight':
                service_type = service
                applicability = SeaFclFreightRateServiceApplicableAt.BOTH.value
            else:
                try:
                    applicability, service_type = str(service).split('_', maxsplit=1)
                except ValueError:
                    raise AppValidationError(f"Invalid service format: {service}")

            service_dto = CreateSeaFclFreightRateServiceRequest.model_validate({
                'sea_fcl_freight_rate_id': freight_rate.id,
                'sea_fcl_freight_rate_version_id': rate_version.id,
                'service_type': service_type,
                'applicability': applicability,
            })

            await CreateSeaFclFreightRateService(request_dto=service_dto, db_session=self.db_session).run()

        if rate_detail.rate_addition_mode != RateAdditionMode.QUICK_ADD.value:
            return
        haulage_legs = ['origin_haulage_leg_1', 'origin_haulage_leg_2', 'destination_haulage_leg_1',
                        'destination_haulage_leg_2']

        for leg in haulage_legs:

            applicability = str(leg).split('_', maxsplit=1)[0]
            transportation_leg = int(str(leg).split('leg_', maxsplit=1)[1])

            is_leg_exists = getattr(self.request_dto, f"is_{leg}", None)

            if not is_leg_exists:
                continue

            mode_key = f"{applicability}_transportation_mode{transportation_leg}"
            transportation_mode = getattr(self.request_dto, mode_key, None)

            service_dto = CreateSeaFclFreightRateServiceRequest.model_validate({
                'sea_fcl_freight_rate_id': freight_rate.id,
                'sea_fcl_freight_rate_version_id': rate_version.id,
                'service_type': ServiceType.HAULAGE_FREIGHT,
                'applicability': applicability,
                'transportation_leg': transportation_leg,
                'transportation_mode': transportation_mode

            })
            await CreateSeaFclFreightRateService(request_dto=service_dto, db_session=self.db_session).run()

    async def _create_rate_version(self, sea_fcl_freight_rate):
        create_dto = CreateSeaFclFreightRateVersionRequest.model_validate(
            {"sea_fcl_freight_rate_id": sea_fcl_freight_rate.id, "remarks": self.request_dto.remarks}
        )

        response = await CreateSeaFclFreightRateVersion(request_dto=create_dto, db_session=self.db_session).run()

        return response
