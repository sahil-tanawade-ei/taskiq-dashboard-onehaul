from app.extensions.base_schema import BaseSchema


class BulkValidateSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    csv_url: str

class BulkValidateSeaFclFreightRatesResponse(BaseSchema):
    pass

