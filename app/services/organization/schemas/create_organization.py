from typing import Optional, List, Union
from pydantic import field_validator

from app.constants.enums.organization_enums import PersonaType
from app.extensions.base_schema import BaseSchema


class CreateOrganizationResponseDto(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int


class CreateOrganizationRequestDto(BaseSchema):
    legal_name: str
    trade_name: str
    country_id: int
    persona: list[PersonaType] | None = None

 