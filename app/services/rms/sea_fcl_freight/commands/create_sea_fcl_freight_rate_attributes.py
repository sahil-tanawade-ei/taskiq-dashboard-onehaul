from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import RateAdditionMode
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_document import CreatRateDocument
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_document import CreateRateDocumentRequest
from app.services.rms.sea_fcl_freight.commands.check_sea_fcl_freight_rate_conflict import (
    CheckSeaFclFreightRateConflict,
)
from app.services.rms.sea_fcl_freight.commands.create_sea_fcl_freight_rate_charge import (
    CreateSeaFclFreightRateCharge,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_service_repository import (
    SeaFclFreightRateServiceRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_version_repository import (
    SeaFclFreightRateVersionRepository,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    CreateSeaFclFreightRateAttributesRequest,
    CreateSeaFclFreightRateAttributesResponse,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_charge import (
    CreateSeaFclFreightRateChargeRequest,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateUpdate
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceUpdate,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionUpdate,
)


class CreateSeaFclFreightRateAttributes(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CreateSeaFclFreightRateAttributesRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.request = request
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.fcl_freight_rate_version_repo = SeaFclFreightRateVersionRepository(db_session=db_session)
        self.fcl_freight_rate_service_repo = SeaFclFreightRateServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSeaFclFreightRateAttributesResponse:
        query = select(SeaFclFreightRate).options(
            selectinload(SeaFclFreightRate.rate_detail)
        ).where(SeaFclFreightRate.id == self.request_dto.sea_fcl_freight_rate_id)

        sea_fcl_freight_rate_result = await self.fcl_freight_rate_repo.execute_query(query)

        if not sea_fcl_freight_rate_result:
            raise AppValidationError(details={"sea_fcl_freight_rate_id": "invalid sea fcl freight rate id"})

        fcl_freight_rate = sea_fcl_freight_rate_result[0]

        if not fcl_freight_rate:
            raise AppValidationError(details={"sea_fcl_freight_rate_id": "invalid sea fcl freight rate id"})

        await self._update_rate_version(fcl_freight_rate)
        await self._update_rate_services()

        conflicted_rate = await self._check_for_conflicts(fcl_freight_rate)

        # is_conflict = conflicted_rate is not None
        await self._activate_fcl_freight_rate(fcl_freight_rate)

        # if not is_conflict:
        #     await self._activate_fcl_freight_rate(fcl_freight_rate)

        await self._create_rate_document(fcl_freight_rate.rate_detail_id, fcl_freight_rate.id)

        if self.request_dto.rate_source_id:
            await self._update_fcl_freight_rate(fcl_freight_rate)

        return CreateSeaFclFreightRateAttributesResponse(
            sea_fcl_freight_rate_id=self.request_dto.sea_fcl_freight_rate_id,
            is_conflict=False,
            conflicted_rate_id=conflicted_rate.id if conflicted_rate else None
        )

    async def _update_rate_version(self, fcl_freight_rate):
        update_dto = SeaFclFreightRateVersionUpdate.model_validate(
            {
                "id": fcl_freight_rate.current_version_id,
                **self.request_dto.to_dict(mode='python')
            }
        )
        await self.fcl_freight_rate_version_repo.update_fcl_freight_rate_version(update_dto=update_dto)

    async def _update_rate_services(self):
        for service in self.request_dto.services:
            update_dto = SeaFclFreightRateServiceUpdate.model_validate(service)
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

    async def _check_for_conflicts(self, fcl_freight_rate):
        conflict_command = CheckSeaFclFreightRateConflict(
            sea_fcl_freight_rate_id=fcl_freight_rate.id,
            db_session=self.db_session,
            request=self.request
        )

        conflict_response = await conflict_command.run()

        return conflict_response

    async def _activate_fcl_freight_rate(self, fcl_freight_rate):
        if fcl_freight_rate.rate_detail.rate_addition_mode in (
                RateAdditionMode.QUICK_ADD.value, RateAdditionMode.MANUAL_BULK_ADD.value
        ):
            await self.rate_detail_repo.mark_as_active(fcl_freight_rate.rate_detail)
            await self.fcl_freight_rate_repo.mark_as_active(fcl_freight_rate)

    async def _create_rate_document(self, rate_detail_id: int, sea_fcl_freight_rate_id: int):
        if not self.request_dto.rate_proofs:
            return

        for proof in self.request_dto.rate_proofs:
            create_document_request = CreateRateDocumentRequest.model_validate(
                {**proof.to_dict(), "rate_detail_id": rate_detail_id,
                 "sea_fcl_freight_rate_id": sea_fcl_freight_rate_id}
            )

            await CreatRateDocument(request_dto=create_document_request, db_session=self.db_session).run()

    async def _update_fcl_freight_rate(self, fcl_freight_rate):
        dto = SeaFclFreightRateUpdate(rate_source_id=self.request_dto.rate_source_id)

        await self.fcl_freight_rate_repo.update_sea_fcl_freight_rate(fcl_freight_rate.id, dto)
