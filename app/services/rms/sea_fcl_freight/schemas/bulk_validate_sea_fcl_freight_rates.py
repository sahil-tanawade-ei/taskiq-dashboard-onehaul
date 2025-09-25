from app.extensions.base_schema import BaseSchema


class BaseBulkValidateSeaFclFreightRates(BaseSchema):
    rate_detail_id: int
    csv_url: str


class BulkValidateSeaFclFreightRatesRequest(BaseBulkValidateSeaFclFreightRates):
    rate_detail_session_id: int | None = None


class BulkValidateSeaFclFreightRatesResponse(BaseSchema):
    rate_detail_id: int
    csv_url: str
