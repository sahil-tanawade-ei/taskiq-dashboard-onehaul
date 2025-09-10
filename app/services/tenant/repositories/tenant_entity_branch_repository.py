from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.tenant_enums import TenantState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_entity_branch import TenantEntityBranch
from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchCreate,
    TenantEntityBranchRead,
    TenantEntityBranchUpdate,
)


class TenantEntityBranchRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantEntityBranch)

    async def create_branch(self, create_dto: TenantEntityBranchCreate) -> TenantEntityBranchRead:
        """Create a new tenant entity branch or update existing auto-created branch"""
        try:
            # Check if there's an existing auto-created branch for this tenant_entity
            existing_auto_branch = await self.find_auto_created_branch_by_entity(create_dto.tenant_entity_id)

            if existing_auto_branch:
                # Update the existing auto-created branch instead of creating new one
                update_data = create_dto.to_dict()
                update_data['is_auto_created'] = False  # Set to false as it's now manually created

                for field, value in update_data.items():
                    if hasattr(existing_auto_branch, field):
                        setattr(existing_auto_branch, field, value)

                await self.db_session.flush()
                return TenantEntityBranchRead.model_validate(existing_auto_branch)
            else:
                # Create new branch as normal
                branch_data = create_dto.to_dict()
                tenant_entity_branch = TenantEntityBranch(**branch_data)
                tenant_entity_branch = await self.add_and_flush(tenant_entity_branch)
                return TenantEntityBranchRead.model_validate(tenant_entity_branch)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant entity branch: {e!s}") from e

    async def update_branch(self, update_dto: TenantEntityBranchUpdate) -> TenantEntityBranchRead:
        """Update an existing tenant entity branch"""
        try:
            # Find the existing branch
            branch = await self.find_by_id(update_dto.id)
            if not branch:
                raise AppDatabaseError(f"Tenant entity branch with id {update_dto.id} not found")

            # Update only provided fields
            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(branch, field):
                    setattr(branch, field, value)

            await self.db_session.flush()
            return TenantEntityBranchRead.model_validate(branch)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant entity branch: {e!s}") from e

