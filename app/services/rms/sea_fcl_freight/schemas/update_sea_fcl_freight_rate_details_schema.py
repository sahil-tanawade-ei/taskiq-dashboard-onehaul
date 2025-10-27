from app.extensions.base_schema import BaseSchema


class UpdateSeaFclFreightRateDetailRequest(BaseSchema):
    rate_detail_ids: list[int] | None = None
    delete_all_details: bool = False


class UpdateSeaFclFreightRateDetailResponse(BaseSchema):
    success: bool
