from email import message
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginCreate


class CreateMarginScopeRequest(MarginCreate):
    pass


class CreateMarginScopeResponse(BaseSchema):
    id: int
    message: str

