from sqlalchemy.future import select
from sqlalchemy import func
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.constants.enums.location_enums import CreateCluster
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
        except Exception as e:
            raise e
    
    async def update_commodity_group(self, commodity_group_id: int, dto: UpdateCommodityGroupDetailRequestDto) -> TenantCommodityGroups:
        try:
            commodity_group = await self.find_by('id', commodity_group_id)
            if not commodity_group:
                raise AppValidationError(
                    details={"commodity_group_id": f"Commodity Group with id {commodity_group_id} does not exist."}
                )
            for key, value in dto.to_dict(exclude_unset=True).items():
                setattr(commodity_group, key, value)
                
            location = await self.update_and_flush(commodity_group)
            
            return location
        except Exception as e:
            raise e
    
    async def duplicate_name_check(self, dto: CreateCommodityGroupDetailRequestDto) -> bool:
        query = select(TenantCommodityGroups).where(
            func.lower(TenantCommodityGroups.name) == func.lower(dto.name),
            TenantCommodityGroups.tenant_entity_id == dto.tenant_entity_id
        )
        result = await self.execute_query(query)
        return bool(result)
        
        
    async def mark_as_inactive(self, group: TenantCommodityGroups) -> CreateCommodityGroupDetailRead:
        
        if group.state == CreateCluster.DRAFT.value:
            group.is_deleted = True
        group.state = CreateCluster.INACTIVE.value
        updated_group = await self.update_columns(group)
        
        return CreateCommodityGroupDetailRead.model_validate(updated_group)
    