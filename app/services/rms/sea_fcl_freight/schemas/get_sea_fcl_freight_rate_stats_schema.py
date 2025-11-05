from app.extensions.base_schema import BaseSchema


class GetSeaFclFreightRateStatsRequest(BaseSchema):
    rate_detail_id: int


class GetSeaFclFreightRateStatsResponse(BaseSchema):
    total_rates: int

    added_rates_count: int | None = None

    error_free_rates: int | None = None

    processed_rates: int | None = None

    skipped_during_ingestion_rates_count: int | None = None

    errors_count: int | None = None

    remaining_rates: int | None = None
