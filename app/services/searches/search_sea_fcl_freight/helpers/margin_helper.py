from sqlalchemy.ext.asyncio import AsyncSession
from random import randint

from app.constants.enums.margin_enums import ValueExpression, PercentageBase, ApplicableServices, DistributionMethod, \
    MarginType
from app.constants.enums.onefx_enums import TenantOnefxExchangeRateSourceTypes
from app.services.searches.search_sea_fcl_freight.helpers.exchange_rates_helper import ExchangeRatesHelper
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import \
    ServiceChargesMappings


class MarginHelper:
    def __init__(self, db_session: AsyncSession, base_currency: str):
        self.db_session = db_session
        self.margin_attr_key = None
        self.margin_attr_currency_key = None
        self.base_currency = base_currency
        self.exchange_rate_helper = ExchangeRatesHelper(db_session=db_session, base_currency=base_currency)

    async def apply_margin(self, margin_type: MarginType, service_charges_mappings: list[ServiceChargesMappings],
                           exchange_rates: dict):
        self.margin_attr_key = f"{margin_type.value}_margin"
        self.margin_attr_currency_key = f"{margin_type.value}_margin_currency"

        margin_configs = [
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_total",
                "applicable_service": "primary_service",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "absolute_value",
                        "margin_value": 34,
                        "margin_min_value": 15,
                        "margin_max_value": 34,
                        "currency": "PKR"
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_total",
                "applicable_service": "primary_service",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 10,
                        "margin_min_value": 5,
                        "margin_max_value": 15,
                        "currency": "INR"

                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_total",
                "applicable_service": "all_services",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 10,
                        "margin_min_value": 5,
                        "margin_max_value": 15
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_total",
                "applicable_service": "all_services",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 10,
                        "margin_min_value": 5,
                        "margin_max_value": 15
                    }
                ]
            },

            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_unit",
                "applicable_service": "primary_service",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 8,
                        "margin_min_value": 4,
                        "margin_max_value": 12
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_unit",
                "applicable_service": "primary_service",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 8,
                        "margin_min_value": 4,
                        "margin_max_value": 12
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_unit",
                "applicable_service": "all_services",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 8,
                        "margin_min_value": 4,
                        "margin_max_value": 12
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "primary_service_unit",
                "applicable_service": "all_services",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 8,
                        "margin_min_value": 4,
                        "margin_max_value": 12
                    }
                ]
            },

            {
                "margin_value_expressions": "percentage",
                "percentage_base": "shipment_total",
                "applicable_service": "primary_service",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 6,
                        "margin_min_value": 3,
                        "margin_max_value": 10
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "shipment_total",
                "applicable_service": "primary_service",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 6,
                        "margin_min_value": 3,
                        "margin_max_value": 10
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "shipment_total",
                "applicable_service": "all_services",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 6,
                        "margin_min_value": 3,
                        "margin_max_value": 10
                    }
                ]
            },
            {
                "margin_value_expressions": "percentage",
                "percentage_base": "shipment_total",
                "applicable_service": "all_services",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "percentage",
                        "margin_value": 6,
                        "margin_min_value": 3,
                        "margin_max_value": 10
                    }
                ]
            },

            {
                "margin_value_expressions": "absolute_value",
                "percentage_base": "primary_service_total",
                "applicable_service": "primary_service",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "absolute_value",
                        "margin_value": 50,
                        "margin_min_value": 30,
                        "margin_max_value": 70
                    }
                ]
            },
            {
                "margin_value_expressions": "absolute_value",
                "percentage_base": "primary_service_total",
                "applicable_service": "primary_service",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "absolute_value",
                        "margin_value": 50,
                        "margin_min_value": 30,
                        "margin_max_value": 70
                    }
                ]
            },
            {
                "margin_value_expressions": "absolute_value",
                "percentage_base": "primary_service_total",
                "applicable_service": "all_services",
                "distribution": "equal",
                "slabs": [
                    {
                        "margin_type": "absolute_value",
                        "margin_value": 50,
                        "margin_min_value": 30,
                        "margin_max_value": 70
                    }
                ]
            },
            {
                "margin_value_expressions": "absolute_value",
                "percentage_base": "primary_service_total",
                "applicable_service": "all_services",
                "distribution": "weighted",
                "slabs": [
                    {
                        "margin_type": "absolute_value",
                        "margin_value": 50,
                        "margin_min_value": 30,
                        "margin_max_value": 70
                    }
                ]
            }
        ]

        random_num = randint(0, 12)
        margin_config = margin_configs[random_num]
        margin_config = margin_configs[0]
        primary_service_total_amount = 0
        primary_service_line_items_count = 0
        all_services_total_amount = 0
        all_services_line_items_count = 0

        for services_data in service_charges_mappings:
            for charge in services_data.charges or []:
                all_services_total_amount += charge.amount_in_base_currency_default_rate
                all_services_line_items_count += 1
                if services_data.is_primary_service:
                    primary_service_line_items_count += 1
                    primary_service_total_amount += charge.amount_in_base_currency_default_rate

        margin_amount = await self.get_margin_amount(primary_service_total_amount, all_services_total_amount,
                                                     margin_config,
                                                     margin_config['slabs'][0], exchange_rates
                                                     )

        stats = {
            "primary_service_total_amount": primary_service_total_amount,
            "primary_service_line_items_count": primary_service_line_items_count,
            "all_services_total_amount": all_services_total_amount,
            "all_services_line_items_count": all_services_line_items_count
        }

        self.distribute_margin_amount(margin_amount, service_charges_mappings, margin_config,
                                      margin_config['slabs'][0],
                                      stats)

    async def get_margin_amount(self, primary_service_total_amount, all_services_total_amount, margin_config, slab,
                                exchange_rates):
        margin_value_expressions = margin_config['margin_value_expressions']

        margin_amount = 0
        base_amount_applicability = margin_config['percentage_base']

        if base_amount_applicability == PercentageBase.PRIMARY_SERVICE_TOTAL.value:
            base_amount = primary_service_total_amount
        elif base_amount_applicability == PercentageBase.SHIPMENT_TOTAL.value:
            base_amount = all_services_total_amount
        else:
            base_amount = all_services_total_amount

        if margin_value_expressions == ValueExpression.PERCENTAGE.value:
            percentage_value = slab['margin_value']
            margin_amount = (base_amount * percentage_value) / 100

            if margin_amount < slab['margin_min_value']:
                margin_amount = slab['margin_min_value']

            if margin_amount > slab['margin_max_value']:
                margin_amount = slab['margin_max_value']

        if margin_value_expressions == ValueExpression.ABSOLUTE_VALUE.value:
            margin_amount = slab['margin_value']

        currency = slab.get('currency')

        if currency and currency != self.base_currency:
            rate = await self.exchange_rate_helper.get_price(exchange_rates, currency, self.base_currency,
                                                             TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value)


            margin_amount = margin_amount * rate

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
            line_item_counts = stats.get('primary_service_line_items_count')
            unit_margin_amount = (margin_amount / line_item_counts)

        for service in services:
            for charge in service.charges:
                if margin_config['distribution'] != DistributionMethod.EQUAL.value:
                    unit_margin_amount = (charge.amount_in_base_currency_default_rate / total_amount) * margin_amount

                setattr(charge, self.margin_attr_key, unit_margin_amount)
                setattr(charge, self.margin_attr_currency_key, slab.get('margin_currency'))
