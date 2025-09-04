from pydantic import BaseModel

from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_schema import TenantRead

class GetTenantRequest(BaseSchema):
    id: int

class GetTenantResponse(TenantRead):
    pass

