from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate


class CreateTenantEntityRequest(TenantEntityCreate):
    pass

class CreateTenantEntityResponse(BaseSchema):
    id: int
    legal_name: str
    short_name: str