from app.extensions.base_schema import BaseSchema


class GetCheckoutExchangeRatesRequest(BaseSchema):
    reference_id: str

class ResponseCheckoutExchangeRate(BaseSchema):
    from_currency: str
    to_currency: str
    rate: float

class GetCheckoutExchangeRatesResponse(BaseSchema):
    exchange_rates: list[ResponseCheckoutExchangeRate]