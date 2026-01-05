from app.extensions.base_schema import BaseSchema


class FetchWeekRangesRequest(BaseSchema):
    days: int | None = 30


class FetchWeekRangesResponse(BaseSchema):
    ranges: list[int] | None



