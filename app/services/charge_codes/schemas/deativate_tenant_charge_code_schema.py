from app.extensions.base_schema import BaseSchema


class DeactivateTenantChargeCodeRequest(BaseSchema):
    id: int



class DeactivateTenantChargeCodeResponse(BaseSchema):
    id: int
    success: bool