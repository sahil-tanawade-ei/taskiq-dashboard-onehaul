from sqlalchemy import select, Select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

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
        try:
            existing_auto_branch = await self.find_or_initialized_by({
                "tenant_entity_id": create_dto.tenant_entity_id,
                "is_auto_created": True
            })

            if existing_auto_branch.id:
                update_data = create_dto.to_dict()
                update_data['is_auto_created'] = False

                for field, value in update_data.items():
                    if hasattr(existing_auto_branch, field):
                        setattr(existing_auto_branch, field, value)

                await self.db_session.flush()

                return TenantEntityBranchRead.model_validate(existing_auto_branch)
            else:
                branch_data = create_dto.to_dict()
                for field, value in branch_data.items():
                    if hasattr(existing_auto_branch, field):
                        setattr(existing_auto_branch, field, value)

                self.db_session.add(existing_auto_branch)
                await self.db_session.flush()

                return TenantEntityBranchRead.model_validate(existing_auto_branch)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to create tenant entity branch: {e!s}") from e

    async def update_branch(self, update_dto: TenantEntityBranchUpdate) -> TenantEntityBranchRead:
        try:
            branch = await self.find_by_id(update_dto.id)
            if not branch:
                raise AppDatabaseError(f"Tenant entity branch with id {update_dto.id} not found")

            update_data = update_dto.to_dict(exclude_unset=True, exclude={'id'})
            for field, value in update_data.items():
                if hasattr(branch, field):
                    setattr(branch, field, value)

            await self.db_session.flush()
            return TenantEntityBranchRead.model_validate(branch)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Failed to update tenant entity branch: {e!s}") from e

    async def get_first_tenant_entity_branch(self, tenant_id: int, tenant_entity_id: int) -> TenantEntityBranchRead:
        branch = await self.db_session.execute(
            select(TenantEntityBranch).where(TenantEntityBranch.tenant_entity_id == tenant_entity_id,
                                             TenantEntityBranch.tenant_id == tenant_id).order_by(
                TenantEntityBranch.created_at.asc()).limit(1)
        )
        branch_instance = branch.scalars().first()
        if branch_instance:
            return TenantEntityBranchRead.model_validate(branch_instance)
        return None

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            TenantEntityBranch.name.ilike(f"%{search_query}%")
        )
