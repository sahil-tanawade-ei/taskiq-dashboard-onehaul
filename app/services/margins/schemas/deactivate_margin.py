from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginRead


class DeactivateMarginRequest(BaseSchema):
    margin_id: int


class DeactivateMarginResponse(BaseSchema):
    margin: MarginRead

