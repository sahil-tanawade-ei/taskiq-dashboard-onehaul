from app.extensions.base_schema import BaseSchema


class SaveRateDetailsRequest(BaseSchema):
    rate_detail_id: int
    csv_url: str | None = None


class SaveRateDetailsResponse(BaseSchema):
    success: bool = True
