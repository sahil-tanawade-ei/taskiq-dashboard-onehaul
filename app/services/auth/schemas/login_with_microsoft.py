from app.extensions.base_schema import BaseSchema


class LoginWithMicrosoftRequest(BaseSchema):
    pass

class LoginWithMicrosoftResponse(BaseSchema):
    redirect_url: str