from app.extensions.base_schema import BaseSchema


class GetSeaFclFreightRateStatsRequest(BaseSchema):
    rate_detail_id: int

class GetSeaFclFreightRateStatsResponse(BaseSchema):
    total_counts: int
    valid_rates: int
    invalid_rates: int
