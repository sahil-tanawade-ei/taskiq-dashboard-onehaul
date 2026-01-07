from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability, CommonChargeCodes
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.charge_code_enums import TenantChargeCodeState
from app.constants.enums.margin_enums import MarginType
from app.constants.enums.onefx_enums import TenantOnefxExchangeRateSourceTypes
from app.constants.enums.rms_enums import SeaFclFreightRateServiceRateSourceType
from app.constants.enums.search_sea_fcl_freight import RateSourceType
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.schemas.search_sea_fcl_freight_rates_schema import (
    SearchSeaFclFreightRatesResponse,
)
from app.services.searches.commands.create_search_service_charge import CreateSearchServicesCharge
from app.services.searches.document_and_admin.commands.create_service import (
    CreateSearchDocumentAndAdminService,
)
from app.services.searches.document_and_admin.schemas.create_search_document_and_admin_schema import (
    CreateSearchDocumentAndAdminServiceRequest,
)
from app.services.searches.haulage_fcl_freight.commands.create_service import (
    CreateSearchHaulageFreightService,
)
from app.services.searches.haulage_fcl_freight.schemas.create_search_haulage_fcl_freight_service_schema import (
    CreateSearchHaulageFreightServiceRequest,
)
from app.services.searches.port_and_terminal.commands.create_service import (
    CreateSearchPortAndTerminalService,
)
from app.services.searches.port_and_terminal.schemas.create_search_port_and_terminal_service_schema import (
    CreateSearchPortAndTerminalServiceRequest,
)
from app.services.searches.schemas.create_search_service_charge_schema import (
    CreateSearchServicesChargeRequest,
)
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeTemp
from app.services.searches.search_sea_fcl_freight.commands.create_routes import (
    CreateSearchSeaFclFreightRoutes,
)
from app.services.searches.search_sea_fcl_freight.commands.create_sea_fcl_freight_rate_card import (
    CreateSearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.commands.create_service import (
    CreateSearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.commands.update_rate_card import (
    UpdateSearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.helpers.exchange_rates_helper import (
    ExchangeRatesHelper,
)
from app.services.searches.search_sea_fcl_freight.helpers.margin_helper import MarginHelper
from app.services.searches.search_sea_fcl_freight.helpers.routes_builder import (
    build_routes_and_point_services,
    get_route_service_key,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_sea_fcl_freight_routes_schema import (
    CreateSeaFclFreightRoutesRequest,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_rate_card_schema import (
    CreateSearchSeaFclFreightRateCardRequest,
)
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import (
    SaveSeaFclFreightRateCardsRequest,
    ServiceChargesMappings,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceCreate,
)
from app.services.searches.search_sea_fcl_freight.schemas.update_search_sea_fcl_freight_rate_card_schema import (
    UpdateSearchSeaFclFreightRateCardRequest,
)


class SaveSeaFclFreightRateCards(AsyncBaseCommand):
    def __init__(self, request_dto: SaveSeaFclFreightRateCardsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_card_id = None
        self.base_currency = self.get_base_currency()
        self.exchange_rate_delta = 0.01
        self.routes_service_mappings = dict()
        self.total_landed_cost = 0.0
        self.margin_mapping = {}

    async def execute(self):
        rates = self.request_dto.rates

        for _merging_key, rates in rates.items():
            rate_card = await self._create_rate_card(rates)
            self.rate_card_id = rate_card.id
            rate_card_services_mappings = []

            exchange_rate_helper = ExchangeRatesHelper(db_session=self.db_session, base_currency=self.base_currency)

            for rate in rates:
                service_charges_mappings = await self.set_service_and_charges(rate, rate_card)
                rate_card_services_mappings.append(service_charges_mappings)

            procuring_entity_id = rates[0].procuring_entity_id

            for service_charges_mappings in rate_card_services_mappings:
                exchange_response = await exchange_rate_helper.set_applicable_exchange_rates(
                    rate_card_services_mappings,
                    TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value
                )

                applicable_exchange_rates = exchange_rate_helper.get_rate_card_exchange_rates()

                rate_card_services_mappings = exchange_response.get('service_charges_mappings')

                margin_helper = MarginHelper(
                    db_session=self.db_session, base_currency=self.base_currency,
                    procuring_entity_id=procuring_entity_id)

                base_margin_attr = await margin_helper.apply_margin(margin_type=MarginType.BASE,
                                                                    service_charges_mappings=service_charges_mappings,
                                                                    exchange_rates=applicable_exchange_rates)
                rate_primary_service_id = base_margin_attr.get('rate_primary_service_id')

                general_margin_attr = await margin_helper.apply_margin(margin_type=MarginType.GENERAL,
                                                                       service_charges_mappings=service_charges_mappings,
                                                                       exchange_rates=applicable_exchange_rates)

                self.margin_mapping[rate_primary_service_id] = {
                    "base_margin": base_margin_attr.get('margin_config'),
                    "general_margin": general_margin_attr.get('margin_config')
                }

                await exchange_rate_helper.reset_amount_to_buy_currency(service_charges_mappings,
                                                                        applicable_exchange_rates,
                                                                        self.base_currency)

                await exchange_rate_helper.apply_exchange_rate_delta(service_charges_mappings,
                                                                     applicable_exchange_rates,
                                                                     self.base_currency, self.exchange_rate_delta)
            applicable_exchange_rates = exchange_rate_helper.get_rate_card_exchange_rates()

            await self.create_services(rate_card_services_mappings)

            await self.update_rate_card(rate_card.id, applicable_exchange_rates)
            await self.create_route()

    async def _create_rate_card(self, rates: list[SearchSeaFclFreightRatesResponse]):
        requirement = self.request_dto.requirement
        rate = rates[0]
        dto = self.get_rate_card_dto(requirement, rate)

        response = await CreateSearchSeaFclFreightRateCard(request_dto=dto, db_session=self.db_session).run()

        return response

    def get_rate_card_dto(self, requirement, rate):
        version_data = rate.version_data
        dto = {
            "search_id": requirement.search_id,
            "requirement_id": requirement.id,
            "validity_basis": version_data.validity_basis,
            "validity_start_date": version_data.validity_start_date,
            "validity_end_date": version_data.validity_end_date,
            "operator_id": rate.operator_id,
        }

        dto = CreateSearchSeaFclFreightRateCardRequest(**dto)
        return dto

    async def set_service_and_charges(self, rate: SearchSeaFclFreightRatesResponse, rate_card):
        service_charges_mappings = []

        services = rate.services
        service_functions_mapping = {
            ServiceType.SEA_FCL_FREIGHT.value: self.get_sea_fcl_freight_services,
            ServiceType.HAULAGE_FREIGHT.value: self.get_haulage_fcl_freight_services,
            ServiceType.DOCUMENTS_AND_ADMIN.value: self.get_document_and_admin_services,
            ServiceType.PORT_AND_TERMINAL.value: self.get_port_and_terminal_services,
        }

        primary_service_mapping = None

        for service in services:
            service_type = service.service_type

            if service_type == ServiceType.SEA_FCL_FREIGHT.value:
                primary_service = await service_functions_mapping[service_type](service, rate,
                                                                                rate_card)
                charges = await self.fetch_search_services_charge(primary_service, service)
                primary_service_mapping = ServiceChargesMappings(**{
                    "rate_service_id": service.id,
                    "service_type": service_type,
                    "is_primary_service": True,
                    "charges": charges,
                    "container_size": rate.container_type,
                    "service_dto": primary_service.to_dict(),
                    "rate_primary_service_id": service.id
                })

        included_services = set()

        rate_primary_service_id = primary_service_mapping.rate_primary_service_id

        for service in services:
            service_type = service.service_type

            service_name = self._format_service_names(
                service_name=service_type,
                applicability=str(service.applicability),
                trans_leg=service.transportation_leg
            )

            included_services.add(service_name)
            if service_type != ServiceType.SEA_FCL_FREIGHT.value:
                response = await service_functions_mapping[service_type](primary_service,
                                                                         service, rate, rate_card)
                charges = await self.fetch_search_services_charge(response, service)
                service_charges_mappings.append(ServiceChargesMappings(**{
                    "rate_service_id": service.id,
                    "service_type": service_type,
                    "is_primary_service": False,
                    "charges": charges,
                    "container_size": primary_service.container_size,
                    "service_dto": response.to_dict(),
                    "rate_primary_service_id": rate_primary_service_id
                }))
        primary_service_dto = primary_service_mapping.service_dto
        primary_service_dto['included_services'] = list(included_services)
        primary_service_mapping.service_dto = primary_service_dto
        service_charges_mappings.append(primary_service_mapping)

        return service_charges_mappings

    async def get_sea_fcl_freight_services(self, service, rate,
                                           rate_card) -> SearchSeaFclFreightServiceCreate:
        requirement = self.request_dto.requirement
        origin_free_days = rate.version_data.origin_free_days
        destination_free_days = rate.version_data.destination_free_days
        container_att = next(
            (attr for attr in requirement.containers_attributes if attr.container_size == rate.container_type),
        )

        dto = {
            "rate_card_id": rate_card.id,
            "origin_location_id": requirement.origin_main_port_id,
            "destination_location_id": rate.destination_main_port_id,
            "movement_type": rate.movement_type,
            "movement_via_location_ids": rate.movement_via_location_ids,
            "operator_id": rate.operator_id,
            "service_provider_id": rate.service_provider_id,
            "is_primary_service": True,
            "origin_free_days": origin_free_days.to_dict(),
            "destination_free_days": destination_free_days.to_dict(),
            "container_id": rate.container_id,
            "container_size": container_att.container_size,
            "containers_count": container_att.containers_count,
            "container_type": requirement.container_type,
            "rate_source_id": rate.id,
            "rate_source_type": RateSourceType.RMS.value,

        }

        dto = SearchSeaFclFreightServiceCreate.model_validate(dto)

        return dto

    async def get_port_and_terminal_services(self, primary_service, service, rate,
                                             rate_card) -> CreateSearchPortAndTerminalServiceRequest:
        if service.applicability == ChargeCodeApplicability.ORIGIN.value:
            location_id = rate.origin_main_port_id
        else:
            location_id = rate.destination_main_port_id

        dto = {
            "rate_card_id": rate_card.id,
            "location_id": location_id,
            "operator_id": primary_service.operator_id,
            "service_provider_id": rate.service_provider_id,
            "is_primary_service": False,
            "primary_service_type": ServiceType.SEA_FCL_FREIGHT.value,
            "applicability": service.applicability,
            "included_in_primary_service": True if service.rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value else False,
            "container_size": primary_service.container_size,
            "containers_count": primary_service.containers_count,
            "container_type": primary_service.container_type,
        }

        dto = CreateSearchPortAndTerminalServiceRequest(**dto)
        return dto

    async def get_document_and_admin_services(self, primary_service, service, rate,
                                              rate_card) -> CreateSearchDocumentAndAdminServiceRequest:
        if service.applicability == ChargeCodeApplicability.ORIGIN.value:
            location_id = rate.origin_main_port_id
        else:
            location_id = rate.destination_main_port_id

        dto = {
            "rate_card_id": rate_card.id,
            "location_id": location_id,
            "operator_id": primary_service.operator_id,
            "service_provider_id": rate.service_provider_id,
            "is_primary_service": False,
            "primary_service_type": ServiceType.SEA_FCL_FREIGHT.value,
            "applicability": service.applicability,
            "included_in_primary_service": True if service.rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value else False,
            "container_size": primary_service.container_size,
            "containers_count": primary_service.containers_count,
            "container_type": primary_service.container_type,

        }

        dto = CreateSearchDocumentAndAdminServiceRequest(**dto)
        return dto

    async def get_haulage_fcl_freight_services(self, primary_service, service, rate,
                                               rate_card) -> CreateSearchHaulageFreightServiceRequest:
        if service.applicability == ChargeCodeApplicability.ORIGIN.value:
            if service.transportation_leg == 1:
                origin_location_id = rate.origin_leg1_location_id or rate.origin_location_id
                destination_location_id = primary_service.origin_location_id
            elif service.transportation_leg == 2:
                origin_location_id = rate.origin_location_id
                destination_location_id = rate.origin_leg1_location_id or primary_service.origin_location_id
            else:
                origin_location_id = None
                destination_location_id = None

        elif service.applicability == ChargeCodeApplicability.DESTINATION.value:
            if service.transportation_leg == 1:
                origin_location_id = primary_service.destination_location_id
                destination_location_id = rate.destination_leg1_location_id or rate.destination_location_id
            elif service.transportation_leg == 2:
                origin_location_id = rate.destination_leg1_location_id or primary_service.destination_location_id
                destination_location_id = rate.destination_location_id
            else:
                origin_location_id = None
                destination_location_id = None

        else:
            origin_location_id = None
            destination_location_id = None

        dto = {
            "rate_card_id": rate_card.id,
            "origin_location_id": origin_location_id,
            "destination_location_id": destination_location_id,
            "operator_id": primary_service.operator_id,
            "service_provider_id": rate.service_provider_id,
            "is_primary_service": False,
            "primary_service_type": ServiceType.SEA_FCL_FREIGHT.value,
            "transportation_leg": service.transportation_leg,
            "applicability": service.applicability,
            "state": "active",
            "included_in_primary_service": True if service.rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value else False,
            "container_size": primary_service.container_size,
            "containers_count": primary_service.containers_count,
            "container_type": primary_service.container_type,
        }

        dto = CreateSearchHaulageFreightServiceRequest(**dto)
        return dto

    async def fetch_search_services_charge(self, response, service):
        requirement = self.request_dto.requirement
        container_attributes = requirement.containers_attributes or {}
        charges = service.sea_fcl_freight_rate_charges
        charges_dto = []

        for charge in charges:
            container_size = response.container_size
            quantity = [attr for attr in container_attributes if attr.container_size == container_size]
            container_attribute = quantity[0]

            dto = {
                "service_type": service.service_type,
                "charge_code": charge.charge_code,
                "charge_code_id": charge.charge_code_id,
                "currency": charge.currency,
                "unit": charge.unit,
                "value": charge.value,
                "buy_price": charge.value,
                "buy_price_currency": charge.currency,
                "included_charge_ids": charge.included_charge_ids,
                "state": TenantChargeCodeState.ACTIVE.value,
                "quantity": 1 if charge.unit in [code.value for code in
                                                 CommonChargeCodes] else container_attribute.containers_count,
                "container_size": container_attribute.container_size,
            }

            dto = SearchServicesChargeTemp(**dto)

            charges_dto.append(dto)
        return charges_dto

    async def create_route(self):
        priority_1_plan = next(
            (plan for plan in self.request_dto.search_routes_plans.routes_plans if plan["priority"] == 1),
            None
        )
        services_mappings = build_routes_and_point_services(priority_1_plan,
                                                            self.request_dto.search_routes_plans.applied_routes_plans)
        routes_services = services_mappings['routes']

        point_sequence_mappings = {

        }

        for route_service in routes_services:
            key = get_route_service_key(route_service)

            selected_service = self.routes_service_mappings.get(key)

            dto = {
                "rate_card_id": self.rate_card_id,
                "origin_location_id": route_service.get("from_location_id"),
                "destination_location_id": route_service.get("to_location_id"),
                "service_type": route_service.get("service_type"),
                "sequence": route_service.get("sequence"),
                "applicability": route_service.get('applicability')
            }
            if selected_service:
                dto["service_id"] = selected_service.id

            try:
                dto = CreateSeaFclFreightRoutesRequest(**dto)
            except Exception:
                pass
            point_sequence_mappings[route_service["from_point"]] = route_service["sequence"]
            point_sequence_mappings[route_service["to_point"]] = route_service["sequence"] + 1

            await CreateSearchSeaFclFreightRoutes(request_dto=dto, db_session=self.db_session).run()

        point_services = services_mappings['point_services']

        for point_service in point_services:
            key = get_route_service_key(point_service)

            selected_service = self.routes_service_mappings.get(key)

            dto = {
                "rate_card_id": self.rate_card_id,
                "origin_location_id": point_service.get("location_id"),
                "service_type": point_service.get("service_type"),
                "is_point_service": True,
                "applicability": point_service.get('applicability'),
                "sequence": point_sequence_mappings.get(point_service["point"])
            }

            if selected_service:
                dto["service_id"] = selected_service.id

            try:
                dto = CreateSeaFclFreightRoutesRequest(**dto)
            except Exception:
                pass

            await CreateSearchSeaFclFreightRoutes(request_dto=dto, db_session=self.db_session).run()

    def get_base_currency(self):
        return 'USD'

    async def create_search_services_charge(self, service):
        for charge in (service.charges or []):
            dto = {
                "service_id": service.search_service_id,
                "service_type": service.service_type,
                "charge_code": charge.charge_code,
                "charge_code_id": charge.charge_code_id,
                "unit": charge.unit,
                "buy_price": charge.buy_price,
                "buy_price_currency": charge.buy_price_currency,
                "base_price": charge.base_price,
                "included_charge_ids": charge.included_charge_ids,
                "state": charge.state,
                "quantity": charge.quantity,
                "total_price": charge.total_price,
                "unit_price": charge.unit_price,
                "base_margin": charge.base_margin,
                "base_margin_currency": charge.base_margin_currency,
                "general_margin": charge.general_margin,
                "general_margin_currency": charge.general_margin_currency,
                "exchange_rate_delta_amount": charge.exchange_rate_delta_amount,
                "standard_sell_price": charge.standard_sell_price,
                "demand_margin": 0.0,
                "demand_margin_currency": None,

            }

            self.total_landed_cost += dto.get('total_price') or 0.0

            dto = CreateSearchServicesChargeRequest(**dto)

            await CreateSearchServicesCharge(request_dto=dto, db_session=self.db_session).run()

    async def update_rate_card(self, rate_card_id, exchange_rates):
        dto = UpdateSearchSeaFclFreightRateCardRequest(exchange_rates=exchange_rates, id=rate_card_id,
                                                       total_landed_cost=self.total_landed_cost)

        await UpdateSearchSeaFclFreightRateCard(request_dto=dto, db_session=self.db_session).run()

    async def create_services(self, service_charges_mappings):
        service_function_mappings = {
            ServiceType.HAULAGE_FREIGHT.value: self.create_haulage_fcl_freight_service,
            ServiceType.DOCUMENTS_AND_ADMIN.value: self.create_document_and_admin_service,
            ServiceType.PORT_AND_TERMINAL.value: self.create_port_and_terminal_service,
        }

        common_charge_mappings = {}
        for service_data in service_charges_mappings:
            for service in service_data:
                for charge in service.charges:
                    if charge.unit in [code.value for code in CommonChargeCodes]:
                        charge.quantity = 1
                        key = f"{service.service_type}-{charge.charge_code}"
                        exiting_amount = common_charge_mappings.get(key, 0.0)

                        if charge.unit_price > exiting_amount:
                            exiting_amount = charge.unit_price
                        common_charge_mappings[key] = exiting_amount

        for service_data in service_charges_mappings:
            for service in service_data:
                for charge in service.charges:

                    if charge.unit in [code.value for code in CommonChargeCodes]:
                        charge.quantity = 1
                        key = f"{service.service_type}-{charge.charge_code}"
                        if common_charge_mappings.get(key) and charge.unit_price != common_charge_mappings.get(key):
                            charge.state = 'inactive'

        primary_service_data = {

        }

        for service_data in service_charges_mappings:
            all_services_total_amount = 0.0
            all_services_total_amount_currency = self.base_currency
            rate_primary_service_id = None
            for service in service_data:

                if not rate_primary_service_id:
                    rate_primary_service_id = service.rate_primary_service_id
                total_price = 0.0

                for charge in service.charges:
                    if charge.state == 'active':
                        charge.total_price = (charge.unit_price or 0.0) * (charge.quantity or 1)
                        total_price += charge.total_price

                all_services_total_amount += total_price

                service_dto = service.service_dto
                service_dto['total_amount'] = total_price
                service_dto['total_amount_currency'] = self.base_currency
                service.service_dto = service_dto

            primary_service_data[rate_primary_service_id] = {
                "all_services_total_amount": all_services_total_amount,
                "all_services_total_amount_currency": all_services_total_amount_currency}

        for service_data in service_charges_mappings:
            primary_service = None
            for service in service_data:
                if service.is_primary_service:
                    primary_service = await self.create_sea_fcl_freight_service(primary_service_data, service)
                    service.search_service_id = primary_service.id

                    await self.create_search_services_charge(service)
            for service in service_data:
                if not service.is_primary_service:
                    response = await service_function_mappings[service.service_type](primary_service, service)
                    service.search_service_id = response.id
                    await self.create_search_services_charge(service)

    async def create_sea_fcl_freight_service(self, primary_service_data, service):
        service_dto = service.service_dto

        service_dto.update(primary_service_data[service.rate_primary_service_id])

        dto = SearchSeaFclFreightServiceCreate(**service_dto)

        base_margin = self.margin_mapping[service.rate_primary_service_id].get('base_margin')
        dto.base_margin_attributes = base_margin
        general_margin = self.margin_mapping[service.rate_primary_service_id].get('general_margin')
        dto.general_margin_attributes = general_margin

        primary_service = await CreateSearchSeaFclFreightService(request_dto=dto, db_session=self.db_session).run()

        self.routes_service_mappings[ServiceType.SEA_FCL_FREIGHT.value] = primary_service

        return primary_service

    async def create_haulage_fcl_freight_service(self, primary_service, service):
        dto = service.service_dto
        dto['primary_service_id'] = primary_service.id
        dto = CreateSearchHaulageFreightServiceRequest(**dto)
        response = await CreateSearchHaulageFreightService(request_dto=dto, db_session=self.db_session).run()

        service_sort_key = f"{response.applicability}-haulage_fcl_freight-l{response.transportation_leg}"
        self.routes_service_mappings[service_sort_key] = response

        return response

    async def create_document_and_admin_service(self, primary_service, service):
        dto = service.service_dto
        dto['primary_service_id'] = primary_service.id

        dto = CreateSearchDocumentAndAdminServiceRequest(**dto)
        response = await CreateSearchDocumentAndAdminService(request_dto=dto,
                                                             db_session=self.db_session).run()
        service_sort_key = f"{response.applicability}-{ServiceType.DOCUMENTS_AND_ADMIN.value}"
        self.routes_service_mappings[service_sort_key] = response

        return response

    async def create_port_and_terminal_service(self, primary_service, service):
        dto = service.service_dto
        dto['primary_service_id'] = primary_service.id
        dto = CreateSearchPortAndTerminalServiceRequest(**dto)
        response = await CreateSearchPortAndTerminalService(request_dto=dto,
                                                            db_session=self.db_session).run()
        service_sort_key = f"{response.applicability}-{ServiceType.PORT_AND_TERMINAL.value}"
        self.routes_service_mappings[service_sort_key] = response
        return response

    @staticmethod
    def _format_service_names(
            service_name: str, applicability: str, trans_leg: int | None,
            trans_mode: str = ''
    ) -> str:
        formatted_name = ""

        if applicability and applicability != 'both':
            formatted_name += f"{applicability}_"

        formatted_name += f"{service_name}"

        if trans_leg:
            formatted_name += f"_leg{trans_leg}"
        return formatted_name
