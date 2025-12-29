from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.schemas.create_organization_stakeholder import (
    OrganizationStakeholderCreate,
)
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderRead


class OrganizationStakeholderRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationStakeholder)

    async def create_stakeholder(self, dto: OrganizationStakeholderCreate) -> OrganizationStakeholderRead:
        try:
            stakeholder = OrganizationStakeholder(**dto.to_dict())
            stakeholder = await self.add_and_flush(stakeholder)
            return OrganizationStakeholderRead.model_validate(stakeholder.to_dict())
        except Exception as e:
            raise AppDatabaseError(message="Failed to create organization stakeholder", details={"error": str(e)})

    async def update_stakeholder(
        self,
        organization_stakeholder: OrganizationStakeholder,
        stakeholder_id: int | None = None,
        functional_mapping_id: int | None = None,
    ) -> OrganizationStakeholderRead:
        try:
            if stakeholder_id is not None:
                organization_stakeholder.stakeholder_id = stakeholder_id
            if functional_mapping_id is not None:
                organization_stakeholder.functional_mapping_id = functional_mapping_id

            await self.update_and_flush(organization_stakeholder)
            return OrganizationStakeholderRead.model_validate(organization_stakeholder.to_dict())
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to update organization stakeholder", details={"error": str(e)}
            ) from e

