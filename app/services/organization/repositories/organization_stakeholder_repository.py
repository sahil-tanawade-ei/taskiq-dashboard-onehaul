from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from sqlalchemy.sql.selectable import Select

from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.schemas.create_organization_stakeholder import (
    OrganizationStakeholderCreate,
)
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderRead
from app.services.users.models.user import User


class OrganizationStakeholderRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationStakeholder)

    async def create_stakeholder(self, dto: OrganizationStakeholderCreate) -> OrganizationStakeholderRead:
        try:
            stakeholder = OrganizationStakeholder(**dto.to_dict())
            stakeholder = await self.add_and_flush(stakeholder)
            return OrganizationStakeholderRead.model_validate(stakeholder)
        except Exception as e:
            raise AppDatabaseError(message="Failed to create organization stakeholder", details={"error": str(e)})

    async def update_stakeholder(
        self,
        organization_stakeholder: OrganizationStakeholder,
        **update_data: dict,
    ) -> OrganizationStakeholderRead:
        try:
            for key, value in update_data.items():
                if hasattr(organization_stakeholder, key):
                    setattr(organization_stakeholder, key, value)

            await self.update_and_flush(organization_stakeholder)
            return OrganizationStakeholderRead.model_validate(organization_stakeholder)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to update organization stakeholder", details={"error": str(e)}
            ) from e

    async def mark_as_inactive(self, organization_stakeholder: OrganizationStakeholder) -> OrganizationStakeholderRead:
        try:
            organization_stakeholder.state = OrganizationStakeholderState.INACTIVE.value
            await self.update_and_flush(organization_stakeholder)
            return OrganizationStakeholderRead.model_validate(organization_stakeholder)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to deactivate organization stakeholder", details={"error": str(e)}
            ) from e

    async def mark_as_active(self, organization_stakeholder: OrganizationStakeholder) -> OrganizationStakeholderRead:
        try:
            organization_stakeholder.state = OrganizationStakeholderState.ACTIVE.value
            await self.update_and_flush(organization_stakeholder)
            return OrganizationStakeholderRead.model_validate(organization_stakeholder)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to activate organization stakeholder", details={"error": str(e)}
            ) from e

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        """Filter stakeholders by searching in stakeholder user name and email."""
        if not search_query or not search_query.strip():
            return query
        
        search_term = f"%{search_query.strip()}%"
        query = query.join(OrganizationStakeholder.stakeholder)
        
        return query.where(
            or_(
                User.name.ilike(search_term),
                User.email.ilike(search_term)
            )
        )
