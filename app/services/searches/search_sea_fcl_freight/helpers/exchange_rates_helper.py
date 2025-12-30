from app.utils.currency_conversion import get_converted_amount


def get_currency_conversion_key(from_currency, to_currency):
    return f"{from_currency}_{to_currency}"


class ExchangeRatesHelper:
    def __init__(self, service_charges_mappings, base_currency):
        self.service_charges_mappings = service_charges_mappings
        self.base_currency = base_currency
        self.exchange_rates = dict()

    async def fetch_charges_exchange_rates(self, service_charges_mappings, source, base_currency, db_session):
        base_currency_key = get_currency_conversion_key(base_currency, base_currency)
        exchange_rates = {
            base_currency_key: 1.0
        }

        for service in service_charges_mappings:
            if service.get('charges'):
                for charge in service.get('charges'):
                    currency = charge.buy_price_currency

                    key = get_currency_conversion_key(currency, base_currency)
                    reverse_key = get_currency_conversion_key(base_currency, currency)

                    if exchange_rates.get(key):
                        rate = exchange_rates.get(key)
                        charge.converted_base_amount = charge.buy_price * rate
                    else:

                        rate = await get_converted_amount(db_session=db_session,
                                                          amount=1,
                                                          from_currency=currency,
                                                          to_currency=base_currency,
                                                          source=source
                                                          )
                        charge.converted_base_amount = charge.buy_price * rate
                        exchange_rates[key] = rate
                        exchange_rates[reverse_key] = 1 / rate

        return exchange_rates

    def reset_amount_to_buy_currency(self, service_charges_mappings, exchange_rates, base_currency):
        for service in service_charges_mappings:
            for charge in service.get('charges'):
                amount = charge.converted_base_amount

                key = get_currency_conversion_key(base_currency, charge.buy_price_currency)

                original_currency_amount = amount * exchange_rates[key]

                charge.reset_original_currency_amount = original_currency_amount
