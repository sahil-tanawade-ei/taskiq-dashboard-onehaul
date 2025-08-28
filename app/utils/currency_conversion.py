def get_converted_amount(amount: float, from_currency: str, to_currency: str) -> float:
    if not amount:
        return 0.0

    if from_currency == to_currency:
        return amount

    if from_currency == "INR" and to_currency == "USD":
        # Example conversion rate from INR to USD
        conversion_rate = 0.012
    elif from_currency == "USD" and to_currency == "INR":
        # Example conversion rate from USD to INR
        conversion_rate = 83.33
    else:
        conversion_rate = 1.0
    return amount * conversion_rate
