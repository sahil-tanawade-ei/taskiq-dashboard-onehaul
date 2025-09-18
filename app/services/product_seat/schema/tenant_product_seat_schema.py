from app.extensions.base_schema import BaseSchema


class BaseTenantProductSeat(BaseSchema):
    name: str


class TenantProductSeatCreate(BaseTenantProductSeat):
    pass


class TenantProductSeatRead(BaseTenantProductSeat):
    id: int


class TenantProductSeatUpdate(BaseSchema):
    id: int
    name: str | None = None


class TenantProductSeatReadSummary(BaseSchema):
    id: int
    name: str
