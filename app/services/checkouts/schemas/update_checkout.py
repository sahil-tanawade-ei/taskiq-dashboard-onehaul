from app.extensions.base_schema import BaseSchema


class UpdateCheckout(BaseSchema):
    reference_id: str
    status: str