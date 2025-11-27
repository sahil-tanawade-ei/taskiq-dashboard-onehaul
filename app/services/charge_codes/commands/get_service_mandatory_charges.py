from sqlalchemy import select, or_, literal
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability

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
        self.tenant_entity_ids = request_dto.tenant_entity_ids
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
        applicability = dto.applicability

        if isinstance(applicability, str):
            applicability_list = [applicability]
        else:
            applicability_list = applicability

        if ChargeCodeApplicability.BOTH.value not in applicability_list:
            applicability_list.append(ChargeCodeApplicability.BOTH.value)

        query = (
            select(TenantChargeCode)
            .join(TenantChargeCode.services)
            .where(
                TenantChargeCodeService.service_type == dto.service_type,
                TenantChargeCodeService.applicability.in_(applicability_list),
                TenantChargeCodeService.is_mandatory.is_(True)
            )

        )
        tenant_entity_ids = TenantChargeCode.tenant_entity_ids

        overlap_conditions = [tenant_entity_ids.any(item) for item in self.tenant_entity_ids]

        query.where(
            or_(
                *overlap_conditions,
                tenant_entity_ids.is_(None),
                tenant_entity_ids == literal([]),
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
