from app.extensions.base_schema import BaseSchema


class BackSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    csv_url: str | None = None
    reset_csv_data: bool = False


class BackSeaFclFreightRatesResponse(BaseSchema):
    success: bool = True
