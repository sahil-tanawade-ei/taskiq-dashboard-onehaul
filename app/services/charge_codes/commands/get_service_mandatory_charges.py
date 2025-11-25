from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.schemas.get_service_mandatory_charges import (
    GetServiceMandatoryChargesRequest,
    GetServiceMandatoryChargesResponse,
    ServiceMandatoryChargesRequest,
    ServiceMandatoryChargesResponse,
)
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class GetServiceMandatoryCharges(AsyncBaseCommand):
    def __init__(self, request_dto: GetServiceMandatoryChargesRequest, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto.data
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> GetServiceMandatoryChargesResponse:
        response_dtos = []
        for dto in self.request_dto:
            response_dto = await self._get_mandatory_charges(dto)
            response_dtos.append(response_dto)

        return GetServiceMandatoryChargesResponse.model_validate(
            {"data": response_dtos}
        )

    async def _get_mandatory_charges(
            self, dto: ServiceMandatoryChargesRequest,
    ) -> ServiceMandatoryChargesResponse:
        query = (
            select(TenantChargeCode)
            .join(TenantChargeCode.services)
            .where(
                TenantChargeCodeService.service_type == dto.service_type,
                TenantChargeCodeService.applicability == dto.applicability,
                TenantChargeCodeService.is_mandatory.is_(True),
            )
        )

        charge_codes = await self.charge_code_repo.execute_query(query)

        charges = [
            TenantChargeCodeSummaryRead.model_validate(charge_code)
            for charge_code in charge_codes
        ]

        return ServiceMandatoryChargesResponse.model_validate(
            {"charges": charges, "service_type": dto.service_type, "applicability": dto.applicability}
        )
