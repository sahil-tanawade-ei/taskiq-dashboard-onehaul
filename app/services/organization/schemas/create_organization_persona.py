from typing import Optional
from app.extensions.base_schema import BaseSchema

class CreateOrganizationPersonaResponseDto(BaseSchema):
        organization_id: int
        id: int
        persona_type: str

class CreateOrganizationPersonaRequestDto(BaseSchema):
        organization_id: int
        persona_type: Optional[str] = None

