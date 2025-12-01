from typing import Any
from datetime import datetime
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError
from app.core.error_handler import AppDatabaseError
from sqlalchemy.sql import Select, or_, and_, cast
from sqlalchemy import func, String, Date
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.constants.enums.location_enums import CreateCluster
from app.services.users.models.user import User
from app.services.commodities.models.tenant_commodity_groups import TenantCommodityGroups
from app.services.commodities.schemas.create_tenant_commodity_groups_details import CreateCommodityGroupDetailRequestDto, CreateCommodityGroupDetailRead
from app.services.commodities.schemas.update_tenant_commodity_groups_details import UpdateCommodityGroupDetailRequestDto

class CommodityGroupRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantCommodityGroups)

    async def create_commodity_group(self, dto: CreateCommodityGroupDetailRequestDto) -> TenantCommodityGroups:
        try:
            commodity_group = TenantCommodityGroups(**dto.to_dict())
            await self.add_and_flush(commodity_group)

            return commodity_group
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Commodity creation failed",
                details={"error": str(e)},
            ) from e
    
    async def update_commodity_group(self, commodity_group_id: int, dto: UpdateCommodityGroupDetailRequestDto) -> TenantCommodityGroups:
        try:
            commodity_group = await self.find_by('id', commodity_group_id)
            if not commodity_group:
                raise AppValidationError(
                    details={"commodity_group_id": f"Commodity Group with id {commodity_group_id} does not exist."}
                )
            for key, value in dto.to_dict(exclude_unset=True).items():
                setattr(commodity_group, key, value)
                
            updated_commodity_group = await self.update_and_flush(commodity_group)
            
            return updated_commodity_group
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Commodity update failed",
                details={"error": str(e)},
            ) from e
    
    async def duplicate_name_check(self, dto: CreateCommodityGroupDetailRequestDto) -> bool:
        try:
            query = select(TenantCommodityGroups).where(
                func.lower(TenantCommodityGroups.name) == func.lower(dto.name),
                TenantCommodityGroups.tenant_entity_id == dto.tenant_entity_id
            )
            result = await self.execute_query(query)
            return bool(result)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Duplicate name check failed",
                details={"error": str(e)},
            ) from e
        
        
    async def mark_as_inactive(self, group: TenantCommodityGroups) -> CreateCommodityGroupDetailRead:
        try:
            if group.state == CreateCluster.DRAFT.value:
                group.is_deleted = True
            group.state = CreateCluster.INACTIVE.value
            updated_group = await self.update_columns(group)
            
            return CreateCommodityGroupDetailRead.model_validate(updated_group)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Commodity deactivation failed",
                details={"error": str(e)},
            ) from e
        
    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query.strip()}%" if search_query else "%"


        status_condition = TenantCommodityGroups.state.ilike(search_term)
        name_condition = TenantCommodityGroups.name.ilike(search_term)
        tags_condition = func.array_to_string(
            TenantCommodityGroups.tags, ' '
        ).ilike(search_term)
        status_condition = TenantCommodityGroups.state.ilike(search_term)
        added_by_user_condition = TenantCommodityGroups.added_by_user.has(
            or_(
                User.name.ilike(search_term)
            )
        )
        query = query.where(
            or_(
                cast(TenantCommodityGroups.id, String).ilike(search_term),
                status_condition,
                name_condition,
                tags_condition,
                added_by_user_condition
            )
        )

        return query
    
    
    @staticmethod
    def apply_addition_overlap_filter(query: Select, addition_overlap: dict[str, Any]) -> Select:
        start_date = addition_overlap["addition_start_date"]
        end_date = addition_overlap["addition_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(TenantCommodityGroups.created_at, Date) <= end_date.date(),
            cast(TenantCommodityGroups.created_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)
    