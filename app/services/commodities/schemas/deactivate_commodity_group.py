from app.extensions.base_schema import BaseSchema


class DeactivateCommodityGroupRequest(BaseSchema):
    commodity_group_id: int


class DeactivateCommodityGroupResponse(BaseSchema):
    message: str = "Group deleted successfully."
    commodity_group_id: int
