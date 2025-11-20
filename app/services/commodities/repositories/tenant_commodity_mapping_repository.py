from sqlalchemy import Select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.commodities.models.tenant_commodity_mapping import TenantCommodityMapping
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.services.commodities.schemas.tenant_commodity_mapping_schema import (
    TenantCommodityMappingCreate,
    TenantCommodityMappingRead,
    TenantCommodityMappingUpdate,
)
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRead
)
from app.services.commodities.schemas.create_tenant_commodity_mapping import CreateTenantCommodityMapping
from utility_app.constants.enums.commodity_enums import CommodityLevelMappings
from app.constants.enums.commodity_enums import TenantCommodityGroupsState

class TenantCommodityMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantCommodityMapping)
        
    async def bulk_update_mappings_state(self, child_ids: list[int], group_id: int, new_state: str):
        stmt = (
            update(TenantCommodityMapping)
            .where(
                TenantCommodityMapping.child_tenant_commodity_id.in_(child_ids),
                TenantCommodityMapping.tenant_commodity_group_id == group_id,
                TenantCommodityMapping.is_deleted == False,
            )
            .values(state=new_state)
        )
        await self.db_session.execute(stmt)
        await self.db_session.flush()
        
    async def create_or_upsert_mappings(
        self, dtos: list[CreateTenantCommodityMappingRead]
    ) -> dict:

        try:
            if not dtos:
                return {
                    "created": [],
                    "reactivated": [],
                    "skipped": [],
                    "created_count": 0,
                    "reactivated_count": 0,
                    "skipped_count": 0,
                }

            group_id = dtos[0].tenant_commodity_group_id

            child_ids = [int(d.child_tenant_commodity_id) for d in dtos]

            q = (
                select(TenantCommodityMapping)
                .where(
                    TenantCommodityMapping.tenant_commodity_group_id == group_id,
                    TenantCommodityMapping.child_tenant_commodity_id.in_(child_ids),
                )
            )
            existing_mappings = await self.db_session.execute(q)
            existing_objects = {m.child_tenant_commodity_id: m for m in existing_mappings.scalars().all()}

            to_create_models = []
            reactivated_models = []
            skipped = []

            for d in dtos:
                child_id = int(d.child_tenant_commodity_id)
                existing = existing_objects.get(child_id)

                if existing:
                    is_active = (
                        (getattr(existing, "state", None) is not None and getattr(existing, "state", None) == TenantCommodityGroupsState.ACTIVE.value)
                        and not getattr(existing, "is_deleted", False)
                    )
                    if is_active:
                        skipped.append(existing)
                        continue

                    existing.state = TenantCommodityGroupsState.ACTIVE.value
                    existing.is_deleted = False
                    if hasattr(existing, "edit_state"):
                        existing.edit_state = None
                    reactivated_models.append(existing)
                else:
                    model = TenantCommodityMapping(
                        tenant_commodity_group_id=d.tenant_commodity_group_id,
                        child_tenant_commodity_id=d.child_tenant_commodity_id,
                        parent_tenant_commodity_id=d.parent_tenant_commodity_id,
                        state=TenantCommodityGroupsState.ACTIVE.value,
                        is_deleted=False,
                    )
                    to_create_models.append(model)

            created_models = []
            if reactivated_models:
                for m in reactivated_models:
                    self.db_session.add(m)
                await self.db_session.flush()

            if to_create_models:
                self.db_session.add_all(to_create_models)
                await self.db_session.flush()
                created_models = to_create_models

            created_reads = [TenantCommodityMappingRead.model_validate(m) for m in created_models]
            reactivated_reads = [TenantCommodityMappingRead.model_validate(m) for m in reactivated_models]
            skipped_reads = [TenantCommodityMappingRead.model_validate(m) for m in skipped]

            return {
                "created": created_reads,
                "reactivated": reactivated_reads,
                "skipped": skipped_reads,
                "created_count": len(created_reads),
                "reactivated_count": len(reactivated_reads),
                "skipped_count": len(skipped_reads),
            }
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to upsert tenant commodity mappings",
                details={"error": str(e)},
            ) from e

    async def update_tenant_commodity_mapping(
        self, mapping_id: int, dto: TenantCommodityMappingUpdate
    ) -> TenantCommodityMappingRead:
        try:
            mapping = await self.find_by_id(mapping_id)
            if not mapping:
                raise AppDatabaseError(
                    message="Tenant commodity mapping not found",
                    details={"mapping_id": mapping_id},
                )

            update_data = dto.to_dict()
            for key, value in update_data.items():
                setattr(mapping, key, value)

            mapping = await self.add_and_flush(mapping)
            return TenantCommodityMappingRead.model_validate(mapping)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to update tenant commodity mapping",
                details={"error": str(e), "mapping_id": mapping_id},
            ) from e

    async def get_mappings_by_group_id(
        self, tenant_commodity_group_id: int
    ) -> list[TenantCommodityMappingRead]:
        try:
            query = select(TenantCommodityMapping).where(
                TenantCommodityMapping.tenant_commodity_group_id == tenant_commodity_group_id
            )
            result = await self.db_session.execute(query)
            mappings = result.scalars().all()
            return [TenantCommodityMappingRead.model_validate(mapping) for mapping in mappings]
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch mappings by group ID",
                details={"error": str(e), "tenant_commodity_group_id": tenant_commodity_group_id},
            ) from e

    async def get_mappings_by_parent_commodity_id(
        self, parent_tenant_commodity_id: int
    ) -> list[TenantCommodityMappingRead]:
        try:
            query = select(TenantCommodityMapping).where(
                TenantCommodityMapping.parent_tenant_commodity_id == parent_tenant_commodity_id
            )
            result = await self.db_session.execute(query)
            mappings = result.scalars().all()
            return [TenantCommodityMappingRead.model_validate(mapping) for mapping in mappings]
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch mappings by parent commodity ID",
                details={"error": str(e), "parent_tenant_commodity_id": parent_tenant_commodity_id},
            ) from e

    async def get_mappings_by_child_commodity_id(
        self, child_tenant_commodity_id: int
    ) -> list[TenantCommodityMappingRead]:
        try:
            query = select(TenantCommodityMapping).where(
                TenantCommodityMapping.child_tenant_commodity_id == child_tenant_commodity_id
            )
            result = await self.db_session.execute(query)
            mappings = result.scalars().all()
            return [TenantCommodityMappingRead.model_validate(mapping) for mapping in mappings]
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to fetch mappings by child commodity ID",
                details={"error": str(e), "child_tenant_commodity_id": child_tenant_commodity_id},
            ) from e

    async def delete_mapping(self, mapping_id: int) -> bool:
        try:
            mapping = await self.find_by_id(mapping_id)
            if not mapping:
                return False

            await self.db_session.delete(mapping)
            await self.db_session.flush()
            return True
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to delete tenant commodity mapping",
                details={"error": str(e), "mapping_id": mapping_id},
            ) from e

    async def bulk_create_mappings(
        self, dtos: list[CreateTenantCommodityMapping]
    ) -> list[TenantCommodityMappingRead]:
        try:
            mappings = [TenantCommodityMapping(**dto.to_dict()) for dto in dtos]
            self.db_session.add_all(mappings)
            await self.db_session.flush()
            return [TenantCommodityMappingRead.model_validate(mapping) for mapping in mappings]
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to bulk create tenant commodity mappings",
                details={"error": str(e)},
            ) from e

    @staticmethod
    def apply_state_filter(query: Select, state: str) -> Select:
        return query.where(TenantCommodityMapping.state == state)

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            TenantCommodity.description.ilike(f"%{search_query}%")
        )

    @staticmethod
    def apply_group_type_filter(query: Select, group_type: str | None) -> Select:
        if not group_type:
            return query

        level = CommodityLevelMappings[group_type.upper()].value

        query = query.where(
            TenantCommodity.level == level
        )

        return query

