from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_poc import OrganizationPoc
from app.services.organization.schemas.organzation_poc import (
    OrganizationPocCreate,
    OrganizationPocRead,
)


class OrganizationPocRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationPoc)

    async def create_poc(self, dto: OrganizationPocCreate) -> OrganizationPocRead:
        try:
            poc = OrganizationPoc(**dto.to_dict())
            poc = await self.add_and_flush(poc)
            return OrganizationPocRead.model_validate(poc.to_dict())
        except Exception as e:
            raise AppDatabaseError(message="Failed to create organization poc", details={"error": str(e)})


