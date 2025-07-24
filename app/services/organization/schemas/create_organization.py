from app.extensions.base_schema import BaseSchema

class CreateOrganizationResponseDto(BaseSchema):
        legal_name: str
        trade_name: str
        country_id: int

class CreateOrganizationRequestDto(BaseSchema):
        legal_name: str
        trade_name: str
        country_id: int

