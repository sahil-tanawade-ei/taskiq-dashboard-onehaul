from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organzation_poc import BaseOrganizationPoc, OrganizationPocCreate


class CreateOrganizationPocRequestDto(OrganizationPocCreate):
    pass


class CreateOrganizationPocResponseDto(BaseOrganizationPoc):
    id: int
    organization_persona_id: int
    organization_user_id: int | None = None
    state: str
