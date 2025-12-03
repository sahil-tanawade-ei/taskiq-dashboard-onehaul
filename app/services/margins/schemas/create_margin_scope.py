from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginCreate, MarginRead


class CreateMarginScopeRequest(MarginCreate):
    pass


class CreateMarginScopeResponse(BaseSchema):
    id: int
    margin: MarginRead

