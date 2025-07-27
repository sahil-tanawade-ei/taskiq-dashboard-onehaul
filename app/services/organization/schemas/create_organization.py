from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_schema import BaseSchema


class CreateOrganizationRequestDto(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int
    personas: list[OrganizationPersonaType]


class CreateOrganizationResponseDto(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int
