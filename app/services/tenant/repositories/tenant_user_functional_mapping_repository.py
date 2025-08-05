from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.schemas.get_tenant_user_functional_mapping import GetTenantUserFunctionalMappingResponse
from app.services.tenant.schemas.tenant_user_functional_mapping import TenantUserFunctionalMappingRead, \
    TenantUserFunctionalMappingCreate, TenantUserFunctionalMappingUpdate, TenantUserFunctionalMappingEntityRead


class TenantUserFunctionalMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserFunctionalMapping)

    async def create_tenant_user_functional_mapping(self,
                                                    data: TenantUserFunctionalMappingCreate) -> TenantUserFunctionalMappingRead:
        tenant_user_functional_mapping = await self.find_or_initialized_by(
            {"tenant_user_id": data.tenant_user_id, "tenant_entity_id": data.tenant_entity_id,
             "platform_mode": data.platform_mode}
        )

        update_fields = data.to_dict(exclude_unset=True)

        for field, value in update_fields.items():
            setattr(tenant_user_functional_mapping, field, value)

        try:
            await self.add_and_flush(tenant_user_functional_mapping)
            breakpoint()
            return TenantUserFunctionalMappingRead.model_validate(tenant_user_functional_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant creation: {e!s}") from e

    async def update_tenant_user_functional_mapping(self,
                                                    data: TenantUserFunctionalMappingUpdate) -> TenantUserFunctionalMappingRead:
        tenant_user_functional_mapping = await self.find_by_id(data.id)

        update_fields = data.to_dict(exclude_unset=True, exclude={"id"})

        for field, value in update_fields.items():
            setattr(tenant_user_functional_mapping, field, value)

        try:
            self.db_session.add(tenant_user_functional_mapping)
            await self.db_session.flush()
            return TenantUserFunctionalMappingRead.model_validate(tenant_user_functional_mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating tenant: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during tenant update: {e!s}") from e

    async def get_tenant_user_functional_mapping_tenant_user_id(self,
                                                                tenant_user_id: int) -> list[
        TenantUserFunctionalMappingEntityRead]:

        try:
            stmt = (
                select(TenantUserFunctionalMapping)
                .options(joinedload(TenantUserFunctionalMapping.tenant_entity))
                .where(TenantUserFunctionalMapping.tenant_user_id == tenant_user_id)
            )
            result = await self.db_session.execute(stmt)
            mappings = result.scalars().all()

            return [TenantUserFunctionalMappingEntityRead.model_validate(m) for m in mappings]

        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while finding tenant user functional mappings: {e!s}"
            ) from e
        except Exception as e:
            raise AppDatabaseError(
                f"Unexpected error during tenant user functional mappings lookup: {e!s}"
            ) from e
