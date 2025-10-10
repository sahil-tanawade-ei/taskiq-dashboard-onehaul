from app.extensions.base_schema import BaseSchema


class GetSeaFclFreightRateStatsRequest(BaseSchema):
    rate_detail_id: int


class GetSeaFclFreightRateStatsResponse(BaseSchema):
    total_rates: int

    added_rates_count: int

    error_free_rates: int

    skipped_during_ingestion_rates_count: int

    remaining_rates: int
