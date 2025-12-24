from app.extensions.base_schema import BaseSchema


class BaseOrganizationPoc(BaseSchema):
    name: str
    primary_email: str
    alternate_email: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    alternate_mobile_number: str | None = None
    alternate_mobile_country_code: str | None = None
    work_scope: str | None = None


class OrganizationPocCreate(BaseOrganizationPoc):
    organization_persona_id: int
    organization_user_id: int | None = None


class OrganizationPocRead(BaseOrganizationPoc):
    id: int
    organization_persona_id: int
    organization_user_id: int | None = None
    state: str
