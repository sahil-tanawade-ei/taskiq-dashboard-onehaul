from app.extensions.base_schema import BaseSchema


class FetchApplyMarginRequest(BaseSchema):
    margin_type: str
    entity_id: int

class FetchApplyMarginResponse(BaseSchema):
    pass