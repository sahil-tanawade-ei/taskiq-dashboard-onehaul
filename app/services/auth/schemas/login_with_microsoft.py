from app.extensions.base_schema import BaseSchema


class LoginWithMicrosoftRequest(BaseSchema):
    email: str

class LoginWithMicrosoftResponse(BaseSchema):
    redirect_url: str