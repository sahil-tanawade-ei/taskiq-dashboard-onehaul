from app.extensions.base_schema import BaseSchema


class UpdateOrganizationStakeholderRequest(BaseSchema):
    organization_stakeholder_id: int
    organization_persona_id: int
    stakeholder_id: int
    functional_mapping_id: int


class UpdateOrganizationStakeholderResponse(BaseSchema):
    id: int
    state: str

