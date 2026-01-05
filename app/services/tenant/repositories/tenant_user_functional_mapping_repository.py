from sqlalchemy import or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, aliased

from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.schemas.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMappingRequest,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingCreate,
    TenantUserFunctionalMappingRead,
    TenantUserFunctionalMappingUpdate,
    TenantUserFunctionalMappingWithEntity,
    TenantUserFunctionalMappingWithEntityRead,
)
from app.services.users.models.user import User
from app.services.tenant.models.tenant_user import TenantUser


class TenantUserFunctionalMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserFunctionalMapping)

    async def create_tenant_user_functional_mapping(
            self, create_dto: TenantUserFunctionalMappingCreate
    ) -> TenantUserFunctionalMappingRead:
        try:
            mapping_data = create_dto.to_dict(exclude_unset=True)
            tenant_user_functional_mapping = TenantUserFunctionalMapping(**mapping_data)

            await self.add_and_flush(tenant_user_functional_mapping)
            return TenantUserFunctionalMappingRead.model_validate(tenant_user_functional_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while creating tenant user functional mapping: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant user functional mapping creation: {e!s}") from e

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

    async def fetch_by_tenant_user_id(self, dto: GetTenantUserFunctionalMappingRequest) -> list[
        TenantUserFunctionalMappingWithEntityRead]:
        try:
            stmt = select(TenantUserFunctionalMapping)

            stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_entity))

            stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_entity_branch))

            stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_product_unit))

            stmt = stmt.options(joinedload(TenantUserFunctionalMapping.tenant_user).joinedload(TenantUser.user))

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

    async def fetch_oldest_active_entity(self, tenant_user_id: int) -> TenantUserFunctionalMappingWithEntity:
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
                return TenantUserFunctionalMappingWithEntity.model_validate(mapping)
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

    async def duplicate_mapping_exists(
            self,
            tenant_user_id: int,
            tenant_entity_id: int,
            tenant_entity_branch_id: int | None,
            tenant_product_unit_id: int | None,
    ) -> bool:
        try:
            stmt = (
                select(TenantUserFunctionalMapping.id)
                .where(
                    TenantUserFunctionalMapping.tenant_user_id == tenant_user_id,
                    TenantUserFunctionalMapping.tenant_entity_id == tenant_entity_id,
                    TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value,

                    or_(
                        TenantUserFunctionalMapping.tenant_entity_branch_id.is_(None),
                        tenant_entity_branch_id is None,
                        TenantUserFunctionalMapping.tenant_entity_branch_id == tenant_entity_branch_id
                    ),
                    or_(
                        TenantUserFunctionalMapping.tenant_product_unit_id.is_(None),
                        tenant_product_unit_id is None,
                        TenantUserFunctionalMapping.tenant_product_unit_id == tenant_product_unit_id,
                    ),
                )
                .limit(1)
            )

            result = await self.execute_query(stmt)
            return bool(result)

        except SQLAlchemyError as e:
            raise AppDatabaseError(
                "Database error occurred while checking duplicate tenant user functional mapping"
            ) from e

    @staticmethod
    def apply_search_query_filter(query, search_query: str):
        if not search_query:
            return query
        
        user_alias = aliased(User)
        tenant_user_alias = aliased(TenantUser)
        
        query = query.outerjoin(
            tenant_user_alias, TenantUserFunctionalMapping.tenant_user_id == tenant_user_alias.id
        ).outerjoin(
            user_alias, tenant_user_alias.user_id == user_alias.id
        )

        return query.where(
            or_(
                user_alias.name.ilike(f"%{search_query}%")
            )
        )
