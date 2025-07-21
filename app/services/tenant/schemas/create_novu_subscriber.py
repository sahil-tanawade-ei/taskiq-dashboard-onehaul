from typing import Optional, Dict, Any
from pydantic import Field
from app.extensions.base_schema import BaseSchema

class CreateNovuSubscriberRequest(BaseSchema):
    subscriber_id: str = Field(..., description="Unique identifier for the subscriber (user ID)")
    email: str = Field(..., description="Email address of the subscriber")
    first_name: Optional[str] = Field(None, description="First name of the subscriber")
    last_name: Optional[str] = Field(None, description="Last name of the subscriber")
    phone: Optional[str] = Field(None, description="Phone number of the subscriber")
    avatar: Optional[str] = Field(None, description="Avatar URL of the subscriber")

class CreateNovuSubscriberResponse(BaseSchema):
    data: Dict[str, Any] = Field(..., description="Response data from Novu API") 