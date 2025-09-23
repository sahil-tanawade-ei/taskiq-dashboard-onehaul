from app.extensions.base_schema import BaseSchema


class ReviewBulkSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    csv_url: str

class ReviewBulkSeaFclFreightRatesResponse(BaseSchema):
    rate_detail_id: int
