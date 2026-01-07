from app.extensions.base_schema import BaseSchema


class GetCheckoutExchangeRatesRequest(BaseSchema):
    reference_id: str

class ResponseCheckoutExchangeRates(BaseSchema):
    from_currency: str
    to_currency: str
    exchange_rate: float

class GetCheckoutExchangeRatesResponse(BaseSchema):
    exchange_rates: list[ResponseCheckoutExchangeRates]