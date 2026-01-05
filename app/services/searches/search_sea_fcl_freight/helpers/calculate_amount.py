def calculate_total_amount(currency: str,  charges, exchange_rates: dict) -> float:
        total_amount = 0
        for charge in charges:
            amount = charge.amount
            charge_currency = charge.currency

            if charge_currency != currency:
                rate_key = f"{charge_currency}_{currency}"
                if rate_key in exchange_rates:
                    exchange_rate = exchange_rates[rate_key]
                    amount = amount * exchange_rate
                else:
                    raise ValueError(f"Exchange rate from {charge_currency} to {currency} not found.")

            total_amount += amount
        return total_amount


