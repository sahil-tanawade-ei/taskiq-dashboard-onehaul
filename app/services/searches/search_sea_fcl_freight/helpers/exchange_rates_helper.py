from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.onefx_enums import TenantOnefxExchangeRateSourceTypes
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import (
    ServiceChargesMappings,
)
from app.utils.currency_conversion import get_converted_amount


class ExchangeRatesHelper:
    def __init__(self, db_session: AsyncSession,
                 base_currency: str | None = None):
        self.base_currency = base_currency
        self.db_session = db_session
        self.exchange_rates = {}

    async def set_applicable_exchange_rates(self, rate_card_services_mappings: list[list[ServiceChargesMappings]],
                                            source: str):
        if not self.exchange_rates:
            self.exchange_rates = {source:
                {
                    self.base_currency: {self.base_currency: 1.0}
                }
            }
        for services_mappings in rate_card_services_mappings:
            for service in services_mappings:
                if service.charges:
                    for charge in service.charges:
                        currency = charge.buy_price_currency

                        if currency == self.base_currency:
                            charge.base_price = charge.buy_price
                        elif self.exchange_rates.get(source).get(currency) and self.exchange_rates.get(source).get(
                                currency).get(self.base_currency):
                            rate = (self.exchange_rates.get(source) or {}).get(currency).get(self.base_currency)
                            charge.base_price = charge.buy_price * rate
                        else:
                            rate = await get_converted_amount(db_session=self.db_session,
                                                              amount=1,
                                                              from_currency=currency,
                                                              to_currency=self.base_currency,
                                                              source=source
                                                              )
                            charge.base_price = charge.buy_price * rate

                            existing_rates = self.exchange_rates.get(source).get(currency) or {}
                            existing_rates[self.base_currency] = rate

                            self.exchange_rates[source][currency] = existing_rates

                            reverse_rate = await get_converted_amount(db_session=self.db_session,
                                                                      amount=1,
                                                                      from_currency=self.base_currency,
                                                                      to_currency=currency,
                                                                      source=source
                                                                      )

                            existing_reverse_rates = self.exchange_rates.get(source).get(self.base_currency) or {
                                self.base_currency: 1}

                            existing_reverse_rates[currency] = reverse_rate

                            self.exchange_rates[source][self.base_currency] = existing_reverse_rates

        return {"exchange_rates": self.exchange_rates, "service_charges_mappings": rate_card_services_mappings}

    async def reset_amount_to_buy_currency(self, service_charges_mappings, exchange_rates, base_currency):
        for service in service_charges_mappings:
            for charge in service.charges:
                to_currency = charge.buy_price_currency
                from_currency = base_currency

                rate = await self.get_price(exchange_rates, from_currency, to_currency,
                                            TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value
                                            )
                charge.unit_price = (
                        (charge.base_price or 0.0) + (charge.base_margin or 0.0) + (charge.general_margin or 0.0))
                charge.amount_in_buy_currency_rate = charge.unit_price * rate
                charge.standard_sell_price = charge.amount_in_buy_currency_rate

    async def apply_exchange_rate_delta(self, service_charges_mappings, exchange_rates, base_currency, delta):
        for service in service_charges_mappings:
            for charge in service.charges:
                from_currency = charge.buy_price_currency
                to_currency = base_currency
                charge.exchange_rate_delta_amount = 0.0

                if delta > 0.0 and from_currency != to_currency:
                    market_rate = await self.get_price(exchange_rates, from_currency, to_currency,
                                                       TenantOnefxExchangeRateSourceTypes.MARKETPLACE.value
                                                       )

                    rate = market_rate * (1 + delta)
                    diff = rate - market_rate
                    charge.exchange_rate_delta_amount = (charge.unit_price * diff)

                charge.unit_price = (
                        (charge.base_price or 0.0) + (charge.base_margin or 0.0) + (charge.general_margin or 0.0) +
                        (charge.exchange_rate_delta_amount or 0.0))

    async def get_price(self, exchange_rates, from_currency: str, to_currency: str, source):
        if from_currency == to_currency:
            return 1.0

        if not exchange_rates.get(source):
            exchange_rates = {
                source: {
                    to_currency: {
                        to_currency: 1.0,
                    },
                    from_currency: {
                        from_currency: 1.0
                    }
                }
            }

        existing_rates = exchange_rates.get(source).get(from_currency) or {}

        rate = existing_rates.get('to_currency')

        if not existing_rates or rate:
            await self.set_exchange_rates(exchange_rates, from_currency, to_currency, source)

        rate = exchange_rates.get(source).get(from_currency).get(to_currency)

        return rate

    async def set_exchange_rates(self, exchange_rates, from_currency: str, to_currency: str, source):
        rate = await get_converted_amount(db_session=self.db_session,
                                          amount=1,
                                          from_currency=from_currency,
                                          to_currency=to_currency,
                                          source=source
                                          )

        existing_rates = exchange_rates.get(source).get(from_currency) or {}
        existing_rates[to_currency] = rate
        exchange_rates[source][from_currency] = existing_rates

        reverse_rate = await get_converted_amount(db_session=self.db_session,
                                                  amount=1,
                                                  from_currency=to_currency,
                                                  to_currency=from_currency,
                                                  source=source
                                                  )

        existing_reverse_rates = exchange_rates.get(source).get(to_currency)
        existing_reverse_rates[from_currency] = reverse_rate
        exchange_rates[source][to_currency] = existing_reverse_rates

        return rate

    def get_rate_card_exchange_rates(self):
        return self.exchange_rates
