from sqlalchemy.ext.asyncio import AsyncSession
from random import randint
from app.constants.enums.margin_enums import ValueExpression, PercentageBase, ApplicableServices, DistributionMethod, \
    MarginType
from app.constants.enums.onefx_enums import TenantOnefxExchangeRateSourceTypes
from app.services.searches.search_sea_fcl_freight.helpers.exchange_rates_helper import get_currency_conversion_key
from app.utils.currency_conversion import get_converted_amount


class MarginHelper:
    def __init__(self, exchange_rates: dict, base_currency: str, db_session: AsyncSession, margin_type):
        self.exchange_rates = exchange_rates
        self.base_currency = base_currency
        self.db_session = db_session
        self.margin_type = margin_type
        self.margin_attr_key = f"{margin_type}_margin"
        self.margin_attr_currency_key = f"{margin_type}_margin_currency"

    async def apply_margin(self, service_charges_mappings, exchange_rates, base_currency):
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
                        "margin_max_value": 34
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
                        "margin_max_value": 15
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

        primary_service_total_amount = 0
        primary_service_line_items_count = 0
        all_services_total_amount = 0
        all_services_line_items_count = 0

        for services_data in service_charges_mappings:
            for charge in (services_data.get('charges') or []):
                all_services_total_amount += charge.converted_base_amount
                all_services_line_items_count += 1
                if services_data.get('is_primary_service'):
                    primary_service_line_items_count += 1
                    primary_service_total_amount += charge.converted_base_amount

        margin_amount = await self.get_margin_amount(primary_service_total_amount, all_services_total_amount,
                                                     margin_config,
                                                     margin_config['slabs'][0]
                                                     )

        stats = {
            "primary_service_total_amount": primary_service_total_amount,
            "primary_service_line_items_count": primary_service_line_items_count,
            "all_services_total_amount": all_services_total_amount,
            "all_services_line_items_count": all_services_line_items_count
        }
        self.distribute_margin_amount(margin_amount, service_charges_mappings, margin_config, margin_config['slabs'][0],
                                      stats)

    async def get_margin_amount(self, primary_service_total_amount, all_services_total_amount, margin_config, slab,
                                ):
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
            key = get_currency_conversion_key(currency, self.base_currency)

            if not self.exchange_rates.get(key):
                rate = await get_converted_amount(db_session=self.db_session,
                                                  amount=1,
                                                  from_currency=currency,
                                                  to_currency=self.base_currency,
                                                  source=TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value
                                                  )
                self.exchange_rates[key] = rate

            margin_amount = margin_amount * self.exchange_rates[key]

        return margin_amount

    def distribute_margin_amount(self, margin_amount, service_charges_mappings, margin_config, slab, stats):
        services = service_charges_mappings
        total_amount = stats.get('all_services_total_amount')

        if margin_config['applicable_service'] == ApplicableServices.PRIMARY_SERVICE.value:
            services = [service for service in service_charges_mappings if service.get('is_primary_service')]
            total_amount = stats.get('primary_service_total_amount')
        unit_margin_amount = 0

        if margin_config['distribution'] == DistributionMethod.EQUAL.value:
            line_item_counts = stats.get('primary_service_line_items_count')
            unit_margin_amount = (margin_amount / line_item_counts)

        for service in services:
            for charge in service.get('charges'):
                if margin_config['distribution'] != DistributionMethod.EQUAL.value:
                    unit_margin_amount = (charge.converted_base_amount / total_amount) * margin_amount

                setattr(charge, self.margin_attr_key, unit_margin_amount)
                setattr(charge, self.margin_attr_currency_key, slab.get('margin_currency'))
