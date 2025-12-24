from pydantic import BaseModel

from app.extensions.base_schema import BaseSchema


class ChargeCodeExistsRequest(BaseSchema):
    code: str


class ChargeCodeExistsResponse(BaseModel):
    exists: bool
    message: str | None = None
