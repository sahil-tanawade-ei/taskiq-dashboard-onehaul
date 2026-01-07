from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.margin_enums import ValueExpression, PercentageBase, ApplicableServices, DistributionMethod, \
    MarginType, ValueStructure, TierBasis
from app.constants.enums.onefx_enums import TenantOnefxExchangeRateSourceTypes
from app.core.request_context import get_context_headers
from app.constants.enums.margin_enums import RateType
from app.services.margins.commands.get_applicable_margins import GetApplicableMargins
from app.services.margins.schemas.get_applicable_margins import GetApplicableMarginsRequest
from app.services.searches.search_sea_fcl_freight.helpers.exchange_rates_helper import ExchangeRatesHelper
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import \
    ServiceChargesMappings


class MarginHelper:
    def __init__(self, db_session: AsyncSession, base_currency: str, procuring_entity_id: int):
        self.db_session = db_session
        self.margin_attr_key = None
        self.margin_attr_currency_key = None
        self.base_currency = base_currency
        self.service_type = ServiceType.SEA_FCL_FREIGHT
        self.procuring_entity_id = procuring_entity_id
        self.exchange_rate_helper = ExchangeRatesHelper(db_session=db_session, base_currency=base_currency)

    async def apply_margin(self, margin_type: MarginType, service_charges_mappings: list[ServiceChargesMappings],
                           exchange_rates: dict):

        self.margin_attr_key = f"{margin_type.value}_margin"
        self.margin_attr_currency_key = f"{margin_type.value}_margin_currency"

        margin_dto = GetApplicableMarginsRequest(
            service_type=self.service_type,
            rate_type=RateType.GENERAL,
            margin_type=margin_type,
            tenant_entity_id=self.procuring_entity_id
        )
        response = await GetApplicableMargins(
            request_dto=margin_dto,
            db_session=self.db_session
        ).execute()

        margin = response.margin

        if not margin:
            return

        primary_service_total_amount = 0
        primary_service_line_items_count = 0
        all_services_total_amount = 0
        primary_service_unit_amount = 0
        all_services_line_items_count = 0
        containers_count = 1
        rate_primary_service_id = None
        for services_data in service_charges_mappings:
            if services_data.is_primary_service:
                containers_count = services_data.service_dto.get('containers_count') or 1
            rate_primary_service_id = services_data.rate_primary_service_id

            for charge in services_data.charges or []:
                all_services_total_amount += (charge.base_price * charge.quantity)

                all_services_line_items_count += 1

                if services_data.is_primary_service:
                    primary_service_line_items_count += 1
                    primary_service_unit_amount += charge.base_price
                    primary_service_total_amount += (charge.base_price * charge.quantity)

        amount_calculation_data = dict()
        amount_calculation_data["primary_service_total_amount"] = primary_service_total_amount
        amount_calculation_data["primary_service_line_items_count"] = primary_service_line_items_count
        amount_calculation_data["all_services_total_amount"] = all_services_total_amount
        amount_calculation_data["all_services_line_items_count"] = all_services_line_items_count
        amount_calculation_data["containers_count"] = containers_count
        amount_calculation_data['primary_service_unit_amount'] = primary_service_unit_amount

        margin_config = await self.get_applicable_margin(amount_calculation_data, response, exchange_rates)

        if not margin_config:
            return
        slab = margin_config.get('slab')

        if not slab:
            return

        margin_amount = await self.get_margin_amount(amount_calculation_data,
                                                     margin_config,
                                                     slab, exchange_rates
                                                     )

        self.distribute_margin_amount(margin_amount, service_charges_mappings, margin_config,
                                      slab,
                                      amount_calculation_data)
        return {"margin_config": response.to_dict(), "rate_primary_service_id": rate_primary_service_id}

    async def get_margin_amount(self, amount_calculation_data, margin_config, slab,
                                exchange_rates):

        margin_value_expressions = margin_config['margin_value_expressions']

        margin_amount = 0
        base_amount_applicability = margin_config['percentage_base']

        if base_amount_applicability == PercentageBase.PRIMARY_SERVICE_TOTAL.value:
            base_amount = amount_calculation_data.get('primary_service_total_amount')
        elif base_amount_applicability == PercentageBase.SHIPMENT_TOTAL.value:
            base_amount = amount_calculation_data.get('all_services_total_amount')
        else:
            base_amount = amount_calculation_data.get('primary_service_unit_amount')

        currency = slab.get('margin_currency')
        margin_value = slab['margin_value']
        margin_min_value = slab['margin_min_value']
        margin_max_value = slab['margin_max_value']

        if currency and currency != self.base_currency:
            rate = await self.exchange_rate_helper.get_price(exchange_rates, currency, self.base_currency,
                                                             TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value)

            slab['margin_min_value'] = slab['margin_min_value'] * rate
            slab['margin_max_value'] = slab['margin_max_value'] * rate

            if margin_value_expressions == ValueExpression.ABSOLUTE_VALUE.value:
                slab['margin_value'] = slab['margin_value'] * rate

        if margin_value_expressions == ValueExpression.PERCENTAGE.value:
            percentage_value = slab['margin_value']
            margin_amount = (base_amount * percentage_value) / 100

            if margin_amount < slab['margin_min_value']:
                margin_amount = slab['margin_min_value']

            if margin_amount > slab['margin_max_value']:
                margin_amount = slab['margin_max_value']

            if base_amount_applicability == PercentageBase.PRIMARY_SERVICE_UNIT.value:
                margin_amount = margin_amount * amount_calculation_data.get('containers_count')

        if margin_value_expressions == ValueExpression.ABSOLUTE_VALUE.value:
            margin_amount = slab['margin_value']

        slab['margin_value'] = margin_value
        slab['margin_min_value'] = margin_min_value
        slab['margin_max_value'] = margin_max_value

        return margin_amount

    def distribute_margin_amount(self, margin_amount, service_charges_mappings, margin_config, slab, stats,
                                 ):

        services = service_charges_mappings
        total_amount = stats.get('all_services_total_amount')

        if margin_config['applicable_service'] == ApplicableServices.PRIMARY_SERVICE.value:
            services = [service for service in service_charges_mappings if service.is_primary_service]
            total_amount = stats.get('primary_service_total_amount')
        unit_margin_amount = 0

        if margin_config['distribution'] == DistributionMethod.EQUAL.value:
            if margin_config['applicable_service'] == ApplicableServices.ALL_SERVICES.value:
                line_item_counts = stats.get('all_services_line_items_count')
            else:
                line_item_counts = stats.get('primary_service_line_items_count')

            unit_margin_amount = (margin_amount / line_item_counts)

        for service in services:
            for charge in service.charges or []:
                if margin_config['distribution'] == DistributionMethod.WEIGHTED.value:
                    unit_margin_amount = (charge.base_price * charge.quantity / total_amount) * margin_amount
                unit_margin_amount = unit_margin_amount / charge.quantity

                setattr(charge, self.margin_attr_key, unit_margin_amount)
                setattr(charge, self.margin_attr_currency_key, slab.get('margin_currency'))

    async def get_applicable_margin(self, amount_calculation_data, response, exchange_rates) -> dict:
        margin = response.margin

        if not margin or not margin.margin_attributes:
            return None

        margin_attribute = margin.margin_attributes[0]
        margin_attribute_value = margin_attribute.margin_attribute_value

        if not margin_attribute_value or not margin_attribute.margin_slabs:
            return None

        margin_slabs = margin_attribute.margin_slabs

        slab = margin_slabs[0]

        if margin_attribute_value.value_structure == ValueStructure.FLAT.value:
            slab = margin_slabs[0]
        else:
            for slab in margin_slabs:
                if margin_attribute_value.tier_basis == TierBasis.VOLUME.value:
                    matching_key = amount_calculation_data.get('containers_count') or 1

                elif margin_attribute_value.tier_basis == TierBasis.SHIPMENT_TOTAL.value:
                    matching_key = amount_calculation_data.get('all_services_total_amount')

                else:
                    matching_key = amount_calculation_data.get('primary_service_total_amount')

                if slab.slab_currency and slab.slab_currency != self.base_currency:
                    rate = await self.exchange_rate_helper.get_price(exchange_rates, slab.slab_currency,
                                                                     self.base_currency,
                                                                     TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value)
                    lower_limit = (slab.slab_lower_limit or 0) * rate
                    upper_limit = (slab.slab_upper_limit or float('inf')) * rate
                else:
                    lower_limit = slab.slab_lower_limit or 0
                    upper_limit = slab.slab_upper_limit or float('inf')
                if lower_limit <= matching_key < upper_limit:
                    slab = slab
                    break

        return {
            "margin_value_expressions": margin_attribute_value.value_expression,
            "percentage_base": margin_attribute_value.percentage_base,
            "applicable_service": margin_attribute_value.applicable_services,
            "distribution": margin_attribute_value.distribution_method,
            "slab": slab.to_dict(),
        }
