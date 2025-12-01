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
        try:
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
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Commodity mapping update failed",
                details={"error": str(e)},
            ) from e
        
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

            group_id = int(dtos[0].tenant_commodity_group_id)
            seen = set()
            unique_dtos = []
            for d in dtos:
                cid = int(d.child_tenant_commodity_id)
                if cid in seen:
                    continue
                seen.add(cid)
                unique_dtos.append(d)
            dtos = unique_dtos

            created_models = []
            reactivated_models = []
            skipped = []
            intra_request_seen = set()

            for d in dtos:
                child_id = int(d.child_tenant_commodity_id)

                if child_id in intra_request_seen:
                    continue

                filters = {
                    "tenant_commodity_group_id": group_id,
                    "child_tenant_commodity_id": child_id,
                }

                instance = await self.find_or_initialized_by(filters)

                if getattr(instance, "id", None):
                    is_active = (
                        instance.state == TenantCommodityGroupsState.ACTIVE.value
                        and not instance.is_deleted
                    )

                    if is_active:
                        skipped.append(instance)
                    else:
                        instance.state = TenantCommodityGroupsState.ACTIVE.value
                        instance.is_deleted = False
                        if hasattr(instance, "edit_state"):
                            instance.edit_state = None
                        self.db_session.add(instance)
                        reactivated_models.append(instance)

                else:
                    instance.parent_tenant_commodity_id = d.parent_tenant_commodity_id
                    instance.state = TenantCommodityGroupsState.ACTIVE.value
                    instance.is_deleted = False
                    self.db_session.add(instance)
                    created_models.append(instance)

                intra_request_seen.add(child_id)

            await self.db_session.flush()

            return {
                "created": [TenantCommodityMappingRead.model_validate(m) for m in created_models],
                "reactivated": [TenantCommodityMappingRead.model_validate(m) for m in reactivated_models],
                "skipped": [TenantCommodityMappingRead.model_validate(m) for m in skipped],
                "created_count": len(created_models),
                "reactivated_count": len(reactivated_models),
                "skipped_count": len(skipped),
            }
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to create or upsert tenant commodity mappings",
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

