from typing import Dict, Any
from app.extensions.base_schema import BaseSchema

class CreateNovuSubscriberRequest(BaseSchema):
    subscriber_id: str
    email: str
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    avatar: str | None = None

class CreateNovuSubscriberResponse(BaseSchema):
    data: Dict[str, Any]