from app.extensions.base_schema import BaseSchema


class ImportSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    rate_detail_session_id: int | None = None
    stats: dict[str, int] | None = None


class ImportSeaFclFreightRatesResponse(BaseSchema):
    pass
