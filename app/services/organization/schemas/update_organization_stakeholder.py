from app.extensions.base_schema import BaseSchema


class UpdateOrganizationStakeholderRequest(BaseSchema):
    organization_stakeholder_id: int
    stakeholder_id: int | None = None
    functional_mapping_id: int | None = None


class UpdateOrganizationStakeholderResponse(BaseSchema):
    id: int
    state: str

