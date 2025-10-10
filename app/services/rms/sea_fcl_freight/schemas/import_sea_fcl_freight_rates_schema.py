from app.extensions.base_schema import BaseSchema


class ImportSeaFclFreightRatesRequest(BaseSchema):
    rate_detail_id: int
    save_as_draft: bool = False
    rate_detail_session_id: int | None = None


class ImportSeaFclFreightRatesResponse(BaseSchema):
    pass
