from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateChargeState, SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.core.request_context import get_context_headers
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.get_service_mandatory_charges import (
    GetServiceMandatoryCharges,
)
from app.services.charge_codes.commands.list_tenant_charge_code_services import ListTenantChargeCodeServices
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.schemas.get_service_mandatory_charges import (
    GetServiceMandatoryChargesRequest,
)
from app.services.charge_codes.schemas.list_tenant_charge_code_services import ListTenantChargeCodeServicesRequest, \
    AllowedFilterFields as ChargeCodeAllowedFilterFields, ListTenantChargeCodeServicesResponse
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead, TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceWithChargeRead
from app.services.rms.schemas.rate_detail import RateDetailSummary
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateCharge,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_attributes import (
    GetSeaFclFreightRateAttributesRequest,
    GetSeaFclFreightRateAttributesResponse,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithCharges,
    SeaFclFreightRateServiceReadSummaryWithChargesSummary,
)


class GetSeaFclFreightRateAttributes(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateAttributesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateAttributesResponse:
        query = (
            select(SeaFclFreightRate)
            .options(
                selectinload(SeaFclFreightRate.rate_detail),
                selectinload(SeaFclFreightRate.charges),
                selectinload(SeaFclFreightRate.current_rate_version)
                .selectinload(SeaFclFreightRateVersion.services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges)
                .selectinload(SeaFclFreightRateCharge.tenant_charge_code)
            )
            .where(SeaFclFreightRate.id == self.request_dto.sea_fcl_freight_rate_id)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalar_one_or_none()

        if not sea_fcl_freight_rate:
            raise AppValidationError(details={'sea_fcl_freight_rate_id': 'Sea FCL Freight Rate not found.'})

        version = sea_fcl_freight_rate.current_rate_version

        if not version:
            raise AppValidationError(details={'version': 'Current version not found for this rate.'})

        if not version.validity_start_date:
            version.validity_start_date = sea_fcl_freight_rate.rate_detail.source_valid_from
        if not version.validity_end_date:
            version.validity_end_date = sea_fcl_freight_rate.rate_detail.source_valid_to

        data = version.to_dict()
        data["rate_detail"] = RateDetailSummary.model_validate(sea_fcl_freight_rate.rate_detail)
        data['rate_source_id'] = sea_fcl_freight_rate.rate_source_id

        services = await self.prepare_services_with_active_charges(version.services)

        data["services"] = self._sort_services(services)

        response = GetSeaFclFreightRateAttributesResponse.model_validate(data, context={
            "trade_type": sea_fcl_freight_rate.trade_type})

        mandatory_charge_code = await self.fetch_mandatory_charges(response.services)

        for service in response.services:
            await self._attach_mandatory(service, mandatory_charge_code)
            await self._attach_included_charges(service)

        response.state = SeaFclFreightRateState(sea_fcl_freight_rate.state)

        return response

    async def _attach_mandatory(self, service, charge_code_services: list[TenantChargeCodeServiceWithChargeRead]):
        matching_charge_codes = [
            charge_code_service.tenant_charge_code for charge_code_service in charge_code_services
            if charge_code_service.service_type == service.service_type and
               (service.applicability == charge_code_service.applicability or
                charge_code_service.applicability == ChargeCodeApplicability.BOTH.value)
        ]

        if matching_charge_codes:
            service.mandatory_charges =  matching_charge_codes

    async def _get_mandatory_charges(self, service: SeaFclFreightRateServiceReadSummaryWithCharges) -> \
            list[TenantChargeCodeSummaryRead]:
        if service.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            applicability = ChargeCodeApplicability.BOTH
        else:
            applicability = service.applicability
        request_dto = GetServiceMandatoryChargesRequest.model_validate(
            {
                "data": [{"service_type": ServiceType(service.service_type), "applicability": applicability}]
            }
        )

        response = await GetServiceMandatoryCharges(request_dto=request_dto, db_session=self.db_session).run()

        charges = response.data[0].charges if response and response.data[0] else []
        return [TenantChargeCodeSummaryRead.model_validate(charge) for charge in charges]

    async def _attach_included_charges(self, service: SeaFclFreightRateServiceReadSummaryWithCharges):
        all_ids = set()
        for charge in service.sea_fcl_freight_rate_charges:
            if charge.included_charge_ids:
                all_ids.update(charge.included_charge_ids)
        if not all_ids:
            for charge in service.sea_fcl_freight_rate_charges:
                charge.included_charges = []
            return

        query = select(TenantChargeCode).where(TenantChargeCode.id.in_(all_ids))
        result = await self.db_session.execute(query)
        tenant_charge_codes = {charge.id: charge for charge in result.scalars().all()}

        for charge in service.sea_fcl_freight_rate_charges:
            if charge.included_charge_ids:
                charge.included_charges = [
                    TenantChargeCodeSummaryRead.model_validate(tenant_charge_codes[charge_id])
                    for charge_id in charge.included_charge_ids if charge_id in tenant_charge_codes
                ]
            else:
                charge.included_charges = []

    async def fetch_mandatory_charges(self, services: list[SeaFclFreightRateServiceReadSummaryWithChargesSummary])-> list[TenantChargeCodeServiceWithChargeRead]:
        context_headers = get_context_headers()
        service_types = list(set([service.service_type for service in services]))

        filters = ChargeCodeAllowedFilterFields(oh_tenant_id=int(context_headers.get('x-tenant-oh-id')), service_type = service_types, tenant_entity_ids=[int(context_headers.get('tenant_entity_id'))], is_mandatory = True)

        dto = ListTenantChargeCodeServicesRequest(filters=filters)
        response = await ListTenantChargeCodeServices(request_dto=dto, db_session= self.db_session).run()
        return response.data


    async def prepare_services_with_active_charges(self, services):

        prepared_services = []

        for service in services:
            active_charges = []
            for charge in service.sea_fcl_freight_rate_charges:
                if charge.state == SeaFclFreightRateChargeState.ACTIVE.value:
                    active_charges.append(charge)
            service.sea_fcl_freight_rate_charges = active_charges

            validated_service = SeaFclFreightRateServiceReadSummaryWithChargesSummary.model_validate(service)
            validated_service.service_sort_key = self._service_name_sort_key(service)

            prepared_services.append(validated_service)

        return prepared_services

    def _service_name_sort_key(self, service) -> str | None:
        key = f"{service.service_type}"

        if service.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            service_name = key
        elif service.service_type == ServiceType.PORT_AND_TERMINAL.value:
            service_name = f"{service.applicability}-{key}"
        elif service.service_type == ServiceType.DOCUMENTS_AND_ADMIN.value:
            service_name = f"{service.applicability}-{key}"
        elif service.service_type == ServiceType.HAULAGE_FREIGHT.value:
            service_name = f"{service.applicability}-{key}-l{service.transportation_leg}"
        else:
            service_name = None
        return service_name

    def _sort_services(self, services):
        keys = [
            "sea_fcl_freight",
            "origin-haulage_freight-l1",
            "origin-haulage_freight-l2",
            "origin-port_and_terminal",
            "origin-document_and_admin",
            "destination-port_and_terminal",
            "destination-document_and_admin",

            "destination-haulage_freight-l2",
            "destination-haulage_freight-l1",
        ]
        key_order = {key: i for i, key in enumerate(keys)}

        def service_sorter(service):
            return key_order.get(service.service_sort_key, len(keys))

        return sorted(services, key=service_sorter)
