from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.schemas.get_tenant_user_functional_mapping import GetTenantUserFunctionalMappingRequest
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingCreate,
    TenantUserFunctionalMappingRead,
    TenantUserFunctionalMappingUpdate,
    TenantUserFunctionalMappingWithEntityRead,
)


class TenantUserFunctionalMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserFunctionalMapping)

    async def create_tenant_user_functional_mapping(
            self, create_dto: TenantUserFunctionalMappingCreate
    ) -> TenantUserFunctionalMappingRead:
        tenant_user_functional_mapping = await self.find_or_initialized_by(
            {
                "tenant_user_id": create_dto.tenant_user_id,
                "tenant_entity_id": create_dto.tenant_entity_id,
                "platform_mode": create_dto.platform_mode
            }
        )

        update_fields = create_dto.to_dict(exclude_unset=True)

        for field, value in update_fields.items():
            setattr(tenant_user_functional_mapping, field, value)

        try:
            await self.add_and_flush(tenant_user_functional_mapping)
            return TenantUserFunctionalMappingRead.model_validate(tenant_user_functional_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant creation: {e!s}") from e

    async def update_tenant_user_functional_mapping(
            self, update_dto: TenantUserFunctionalMappingUpdate
    ) -> TenantUserFunctionalMappingRead:
        tenant_user_functional_mapping = await self.find_by_id(update_dto.id)

        update_fields = update_dto.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(tenant_user_functional_mapping, field, value)

        try:
            await self.db_session.flush()
            return TenantUserFunctionalMappingRead.model_validate(tenant_user_functional_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant update: {e!s}") from e

    async def fetch_by_tenant_user_id(self, dto: GetTenantUserFunctionalMappingRequest) -> list[TenantUserFunctionalMappingWithEntityRead]:
        try:
            stmt = select(TenantUserFunctionalMapping)

            # Always include tenant_entity
            stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_entity))

            # Load branches - use selectinload if not requested to avoid lazy loading
            if dto.include_branches:
                stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_entity_branch))
            else:
                stmt = stmt.options(selectinload(TenantUserFunctionalMapping.tenant_entity_branch))

            # Load product seats - use selectinload if not requested to avoid lazy loading
            if dto.include_product_seats:
                stmt = stmt.options(joinedload(TenantUserFunctionalMapping.product_seat))
            else:
                stmt = stmt.options(selectinload(TenantUserFunctionalMapping.product_seat))

            stmt = stmt.where(TenantUserFunctionalMapping.tenant_user_id == dto.tenant_user_id)

            result = await self.db_session.execute(stmt)
            mappings = result.scalars().all()

            return [TenantUserFunctionalMappingWithEntityRead.model_validate(m) for m in mappings]

        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while finding tenant user functional mappings: {e!s}"
            ) from e
        except Exception as e:
            raise AppDatabaseError(
                f"Unexpected error during tenant user functional mappings lookup: {e!s}"
            ) from e

    async def fetch_oldest_active_entity(self, tenant_user_id: int) -> TenantUserFunctionalMappingWithEntityRead:
        try:
            stmt = (
                select(TenantUserFunctionalMapping)
                .options(joinedload(TenantUserFunctionalMapping.tenant_entity))
                .where(TenantUserFunctionalMapping.tenant_user_id == tenant_user_id)
                .where(TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value)
                .order_by(TenantUserFunctionalMapping.created_at.asc())
                .limit(1)
            )
            result = await self.db_session.execute(stmt)
            mapping = result.scalars().first()

            if mapping:
                return TenantUserFunctionalMappingWithEntityRead.model_validate(mapping)
            return None
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while finding oldest active entity: {e!s}"
            ) from e
        except Exception as e:
            raise AppDatabaseError(
                f"Unexpected error during oldest active entity lookup: {e!s}"
            ) from e

    async def active_mapping_exists(self, tenant_user_id: int) -> bool:
        try:
            stmt = (
                select(TenantUserFunctionalMapping)
                .where(TenantUserFunctionalMapping.tenant_user_id == tenant_user_id)
                .where(TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value)
                .limit(1)
            )

            result = await self.db_session.execute(stmt)
            mapping = result.scalars().first()

            return mapping is not None

        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while checking for active tenant user functional mappings: {e!s}"
            ) from e
