from app.extensions.base_schema import BaseSchema


class GetMarginTypesCountResponse(BaseSchema):
    base_count: int = 0
    general_count: int = 0
    demand_count: int = 0
    total_count: int = 0

