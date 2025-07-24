from typing import Optional, List, Union
from pydantic import field_validator

from app.extensions.base_schema import BaseSchema

class CreateOrganizationResponseDto(BaseSchema):
        legal_name: str
        trade_name: str
        country_id: int

class CreateOrganizationRequestDto(BaseSchema):
        legal_name: str
        trade_name: str
        country_id: int
        persona: Optional[Union[str, List[str]]] = None


        @field_validator("persona", mode="before")

        @classmethod
        def normalize_persona(cls, v):
                if v is None:
                        return None
                if isinstance(v, str):
                        return [v]
                if isinstance(v, list):
                        return v
                raise ValueError("persona must be a string or list of strings")

