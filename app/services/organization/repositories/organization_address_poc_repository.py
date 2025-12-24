from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_address_poc import OrganizationAddressPoc
from app.services.organization.schemas.create_organization_address_poc import (
    OrganizationAddressPocCreate,
)
from app.services.organization.schemas.organization_address_poc import (
    OrganizationAddressPocRead,
)


class OrganizationAddressPocRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationAddressPoc)

    async def create_address_poc(self, dto: OrganizationAddressPocCreate) -> OrganizationAddressPocRead:
        try:
            address_poc = OrganizationAddressPoc(**dto.to_dict())
            address_poc = await self.add_and_flush(address_poc)
            return OrganizationAddressPocRead.model_validate(address_poc.to_dict())
        except Exception as e:
            raise AppDatabaseError(
                message="Failed to create organization address poc", details={"error": str(e)}
            )


