from sqlalchemy import Select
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

class TenantCommodityMappingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantCommodityMapping)

    async def create_tenant_commodity_mapping(
        self, commodity_list: list[CreateTenantCommodityMappingRead]
    ) -> TenantCommodityMappingRead:
        try:
            response: list[CreateTenantCommodityMappingRead] = []
            for commodity in commodity_list:
                tenant_commodity_mapping = TenantCommodityMapping(**commodity.model_dump())
                tenant_commodity_mapping = await self.add_and_flush(tenant_commodity_mapping)
                response.append(TenantCommodityMappingRead.model_validate(tenant_commodity_mapping))
            return response
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to create tenant commodity mapping",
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
    def apply_display_state_filter(query: Select, display_state: str) -> Select:
        return query.where(TenantCommodityMapping.display_state == display_state)
    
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

