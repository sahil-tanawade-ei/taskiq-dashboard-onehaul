from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import TenantChargeCodeRepository
from app.services.charge_codes.schemas.get_service_mandatory_charges import GetServiceMandatoryChargesRequest, \
    GetServiceMandatoryChargesResponse
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class GetServiceMandatoryCharges(AsyncBaseCommand):
    def __init__(self, request_dto: GetServiceMandatoryChargesRequest, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> GetServiceMandatoryChargesResponse:
        query = select(TenantChargeCode).join(TenantChargeCode.services).where(
            TenantChargeCodeService.service_type == self.request_dto.service_type,
            TenantChargeCode.applied_at.in_([t for t in self.request_dto.applied_at]),
            TenantChargeCodeService.is_mandatory == True
        )

        charge_codes = await self.charge_code_repo.execute_query(query)

        charges = [
            TenantChargeCodeSummaryRead.model_validate(charge_code)
            for charge_code in charge_codes
        ]

        return GetServiceMandatoryChargesResponse.model_validate({"charges": charges})
