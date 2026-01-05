from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.services.locations.schemas.list_locations import (
    AllowedFilterFields as LocationAllowedFilterFields,
)

from app.constants.enums.search_documention_and_admin_charges import (
    SearchDocumentationAndAdminChargesState,
)
from app.constants.enums.searches_enums import SearchServicesChargesState
from app.constants.enums.search_haulage_fcl_freight import SearchHaulageFclFreightState
from app.constants.enums.search_port_and_terminal import SearchPortAndTerminalState
from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightServiceState
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.commands.list_tenant_locations import ListTenantLocations
from app.services.locations.schemas.tenant_location import TenantLocationRequestDto
from app.services.searches.document_and_admin.models.search_document_and_admin_service import (
    SearchDocumentAndAdminService,
)
from app.services.searches.document_and_admin.schemas.search_document_and_admin_schema import \
    SearchDocumentAndAdminServiceWithCharges

from app.services.searches.haulage_fcl_freight.models.search_haulage_fcl_freight_service import (
    SearchHaulageFclFreightService,
)
from app.services.searches.haulage_fcl_freight.schemas.search_haulage_fcl_freight_service_schema import \
    SearchHaulageFclFreightServiceWithCharges

from app.services.searches.models.search_service_charge import SearchServicesCharge
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import (
    SearchPortAndTerminalService,
)
from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import \
    SearchPortAndTerminalServiceWithCharges
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead

from app.services.searches.search_sea_fcl_freight.helpers.routes_builder import _service_rates_name_key
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_route_repository import (
    SearchSeaFclFreightRouteRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.get_rate_card_schema import (
    GetRateCardRequest,
    GetRateCardResponse,
    RateCardChargesObject,
    RateCardServiceObject, ServicesObject, RequestGetCheckoutAdditionalServices,
)

from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import \
    SearchSeaFclFreightServiceRead, SearchSeaFclFreightServiceWithCharges


class GetRateCard(AsyncBaseCommand):
    def __init__(self, request_dto: GetRateCardRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.routes_repo = SearchSeaFclFreightRouteRepository(db_session=db_session)

    async def execute(self) -> GetRateCardResponse:
        stmt = (
            select(SearchSeaFclFreightService)
            .options(
                selectinload(SearchSeaFclFreightService.charges)
                .selectinload(SearchServicesCharge.charge_detail),

                selectinload(SearchSeaFclFreightService.port_and_terminal_services)
                .selectinload(SearchPortAndTerminalService.charges)
                .selectinload(SearchServicesCharge.charge_detail),

                selectinload(SearchSeaFclFreightService.document_and_admin_services)
                .selectinload(SearchDocumentAndAdminService.charges)
                .selectinload(SearchServicesCharge.charge_detail),

                selectinload(SearchSeaFclFreightService.haulage_fcl_freight_services)
                .selectinload(SearchHaulageFclFreightService.charges)
                .selectinload(SearchServicesCharge.charge_detail),

                with_loader_criteria(
                    SearchServicesCharge,
                    SearchServicesCharge.state == SearchServicesChargesState.ACTIVE.value,
                    include_aliases=True,
                ),
            )
            .where(
                SearchSeaFclFreightService.rate_card_id == self.request_dto.rate_card_id
            )
        )

        result = await self.db_session.execute(stmt)

        services = result.scalars().all()

        # services_data = self.fetch_primary_services_data(services)

        primary_services = self.fetch_primary_services(services)
        additional_services = self.fetch_other_services(services)

        # self.fetch_other_services_data(services_data, services)

        # service_data_response = self.format_service_data(services_data)
        return GetRateCardResponse(
            rate_card_id=self.request_dto.rate_card_id,
            primary_services=primary_services,
            additional_services=additional_services,
        )

    def fetch_primary_services(self, services):
        response = []
        for service in services:
            if service.state != SearchSeaFclFreightServiceState.ACTIVE.value:
                continue
            dto = SearchSeaFclFreightServiceWithCharges.model_validate(service)

            dto.charges = [self._build_charge_with_detail(charge) for charge in service.charges]
            response.append(dto)
        return response

    async def _fetch_tenant_locations(self, routes):
        location_ids = set()

        for route in routes:
            if route.origin_location_id is not None:
                location_ids.add(route.origin_location_id)
            if route.destination_location_id is not None:
                location_ids.add(route.destination_location_id)

        filters = LocationAllowedFilterFields(id=list(location_ids))
        dto = TenantLocationRequestDto(filters=filters)
        response = await ListTenantLocations(request_dto=dto, db_session=self.db_session).execute()

        location_id_mappings = {
            location.id: location
            for location in response.data
        }

        return location_id_mappings

    def fetch_primary_services_data(self, services):
        response = {}

        key = ServiceType.SEA_FCL_FREIGHT.value
        service_rates_data = []

        for service in services:
            service_rates_object = RateCardServiceObject(charges=[], service_name=ServiceType.SEA_FCL_FREIGHT,
                                                         container_size=service.container_size, is_primary_service=True)

            if service.state != SearchSeaFclFreightServiceState.ACTIVE.value:
                continue

            charges = service.charges

            charges_results = self._fetch_service_charges(service, charges, None)

            if charges_results:
                service_rates_object.charges = charges_results
            service_rates_data.append(service_rates_object)

        response[key] = service_rates_data

        return response

    def fetch_other_services_data(self, services_data, services):
        service_functions_mapping = {
            ServiceType.HAULAGE_FREIGHT.value: self.fetch_haulage_fcl_freight_charges,
            ServiceType.DOCUMENTS_AND_ADMIN.value: self.fetch_documentation_and_admin_charges,
            ServiceType.PORT_AND_TERMINAL.value: self.fetch_port_and_terminal_charges,
        }

        for service_type, fetch_function in service_functions_mapping.items():
            fetch_function(services_data, services)

    def fetch_haulage_fcl_freight_charges(self, services_data, services):
        for service in services:
            for haulage_service in service.haulage_fcl_freight_services:
                if haulage_service.state != SearchHaulageFclFreightState.ACTIVE.value:
                    continue

                key = _service_rates_name_key(ServiceType.PORT_AND_TERMINAL.value, haulage_service)

                service_rates_data = services_data.get(key)

                if not service_rates_data:
                    service_rates_data = []
                    services_data[key] = service_rates_data

                service_rates_object = RateCardServiceObject(charges=[], service_name=key,
                                                             container_size=service.container_size)

                if haulage_service.included_in_primary_service:
                    service_rates_object.included_in_primary_service = True

                    service_rates_data = services_data[key]

                    service_rates_data.append(service_rates_object)

                    services_data[key] = service_rates_data
                    continue

                charges = haulage_service.charges

                charges_results = self._fetch_service_charges(service, charges, haulage_service)

                service_rates_object.charges = charges_results

                service_rates_data = services_data[key]

                service_rates_data.append(service_rates_object)

                services_data[key] = service_rates_data

    def fetch_documentation_and_admin_charges(self, services_data, services):
        for service in services:
            for doc_admin_service in service.document_and_admin_services:
                if doc_admin_service.state != SearchDocumentationAndAdminChargesState.ACTIVE.value:
                    continue

                key = _service_rates_name_key(ServiceType.PORT_AND_TERMINAL.value, doc_admin_service)

                service_rates_data = services_data.get(key)

                if not service_rates_data:
                    service_rates_data = []
                    services_data[key] = service_rates_data

                service_rates_object = RateCardServiceObject(charges=[], service_name=key,
                                                             container_size=service.container_size)

                if doc_admin_service.included_in_primary_service:
                    service_rates_object.included_in_primary_service = True

                    service_rates_data = services_data[key]

                    service_rates_data.append(service_rates_object)

                    services_data[key] = service_rates_data
                    continue

                charges = doc_admin_service.charges

                charges_results = self._fetch_service_charges(service, charges, doc_admin_service)

                service_rates_object.charges = charges_results

                service_rates_data = services_data[key]

                service_rates_data.append(service_rates_object)

                services_data[key] = service_rates_data

    def fetch_port_and_terminal_charges(self, services_data, services):
        for service in services:
            for port_terminal_service in service.port_and_terminal_services:
                if port_terminal_service.state != SearchPortAndTerminalState.ACTIVE.value:
                    continue

                key = _service_rates_name_key(ServiceType.PORT_AND_TERMINAL.value, port_terminal_service)

                service_rates_data = services_data.get(key)

                if not service_rates_data:
                    service_rates_data = []
                    services_data[key] = service_rates_data

                service_rates_object = RateCardServiceObject(charges=[], service_name=key,
                                                             container_size=service.container_size)

                if port_terminal_service.included_in_primary_service:
                    service_rates_object.included_in_primary_service = True

                    service_rates_data = services_data[key]

                    service_rates_data.append(service_rates_object)

                    services_data[key] = service_rates_data
                    continue

                charges = port_terminal_service.charges

                charges_results = self._fetch_service_charges(service, charges, port_terminal_service)

                service_rates_object.charges = charges_results

                service_rates_data = services_data[key]

                service_rates_data.append(service_rates_object)

                services_data[key] = service_rates_data

    def _fetch_service_charges(self, primary_service, charges, additional_service=None):
        charges_results = []

        for charge in charges:
            if charge.state != SearchServicesChargesState.ACTIVE.value:
                continue

            charge_data = charge.to_dict()
            charge_data['container_size'] = primary_service.container_size

            charge_response_object = RateCardChargesObject(**charge_data)
            charges_results.append(charge_response_object)

        return charges_results

    def format_service_data(self, services_data):
        response = {

        }

        for service_name, data_object in services_data.items():
            if service_name == ServiceType.SEA_FCL_FREIGHT.value:
                key = 'primary_service'
                service_response = response.get(key)

                if not service_response:
                    charges_dto = []

                    for data in data_object:
                        for charge in data.charges:
                            charges_dto.append(charge)

                    service_response = {f"{ServiceType.SEA_FCL_FREIGHT.value}": {
                        "charges": charges_dto,
                        "total_amount": 0,
                        "total_amount_currency": "USD"
                    },
                        "total_amount": 0,
                        "total_amount_currency": "USD"
                    }

                    response['primary_service'] = service_response

            elif 'origin' in service_name:
                key = 'import_services'
                import_services_response = response.get(key)

                if not import_services_response:
                    charges_dto = []

                    for data in data_object:
                        for charge in data.charges:
                            charges_dto.append(charge)

                    import_services_response = {
                        f"{service_name}": {
                            "charges": charges_dto,
                            "total_amount": 0,
                            "total_amount_currency": "USD"
                        },
                        "total_amount": 4,
                        "total_amount_currency": "USD"
                    }

                    response['import_services'] = import_services_response

                else:
                    charges_dto = []

                    for data in data_object:
                        for charge in data.charges:
                            charges_dto.append(charge)

                    import_services_response[f"{service_name}"] = {
                        "charges": charges_dto,
                        "total_amount": 0,
                        "total_amount_currency": "USD"
                    }


            elif 'destination' in service_name:
                key = 'export_services'
                import_services_response = response.get(key)

                if not import_services_response:
                    charges_dto = []

                    for data in data_object:
                        for charge in data.charges:
                            charges_dto.append(charge)

                    import_services_response = {
                        f"{service_name}": {
                            "charges": charges_dto,
                            "total_amount": 0,
                            "total_amount_currency": "USD"
                        },
                        "total_amount": 4,
                        "total_amount_currency": "USD"
                    }

                    response['export_services'] = import_services_response

                else:
                    charges_dto = []

                    for data in data_object:
                        for charge in data.charges:
                            charges_dto.append(charge)

                    import_services_response[f"{service_name}"] = {
                        "charges": charges_dto,
                        "total_amount": 0,
                        "total_amount_currency": "USD"
                    }

        return response

    def fetch_other_services(self, services):
        additional_services = {
            f"{ServiceType.HAULAGE_FREIGHT.value}": [],
            f"{ServiceType.PORT_AND_TERMINAL.value}": [],
            f"{ServiceType.DOCUMENTS_AND_ADMIN.value}": []
        }

        additional_services_obj_mappings = {
            f"{ServiceType.HAULAGE_FREIGHT.value}": SearchHaulageFclFreightServiceWithCharges,
            f"{ServiceType.PORT_AND_TERMINAL.value}": SearchPortAndTerminalServiceWithCharges,
            f"{ServiceType.DOCUMENTS_AND_ADMIN.value}": SearchDocumentAndAdminServiceWithCharges
        }

        for key in additional_services:
            service_key = f"{key}_services"
            for sea_fcl_freight_services in services:
                values = getattr(sea_fcl_freight_services, service_key, None)
                if values:
                    for value in values:
                        existing_values = additional_services[key]
                        dto = additional_services_obj_mappings[key].model_validate(value)
                        dto.charges = [SearchServicesChargeRead.model_validate(charge) for charge in value.charges]
                        existing_values.append(dto)
                        additional_services[key] = existing_values
        dto = RequestGetCheckoutAdditionalServices(**additional_services)

        return dto

    def _build_charge_with_detail(self, charge):
        charge_dto = SearchServicesChargeRead.model_validate(charge)
        if hasattr(charge, 'charge_detail') and charge.charge_detail:
            charge_dto.charge_detail = charge.charge_detail
        else:
            charge_dto.charge_detail = None
        return charge_dto
