from app.constants.enums.organization_enums import OrganizationPersonaType
from app.extensions.base_schema import BaseSchema


class BaseOrganizationUserPersonaTag(BaseSchema):
    persona_type: OrganizationPersonaType
    tenant_entity_id: int
    tag: str


class OrganizationUserPersonaTagCreate(BaseOrganizationUserPersonaTag):
    pass


class OrganizationUserPersonaTagRead(BaseOrganizationUserPersonaTag):
    id: int


class OrganizationUserPersonaTagReadSummary(BaseSchema):
    id: int
    tag: str

