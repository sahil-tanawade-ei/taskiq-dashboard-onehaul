from app.extensions.base_schema import BaseSchema


class DeactivateMarginRequest(BaseSchema):
    margin_id: int


class DeactivateMarginResponse(BaseSchema):
    id: int
    message: str

