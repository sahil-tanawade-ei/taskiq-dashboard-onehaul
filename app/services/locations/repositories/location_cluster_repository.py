from datetime import datetime
from typing import Any

from sqlalchemy import Date, String, func
from sqlalchemy.future import select
from sqlalchemy.sql import Select, and_, cast, or_

from app.constants.enums.location_enums import CreateCluster
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.models.tenant_location_clusters import TenantLocationClusters
from app.services.locations.models.tenant_location_mappings import TenantLocationMapping
from app.services.locations.schemas.create_location_cluster_details import (
    CreateLocationClusterDetailRead,
    CreateLocationClusterDetailRequestDto,
)
from app.services.locations.schemas.update_location_cluster import (
    UpdateLocationClusterDetailRequestDto,
)
from app.services.users.models.user import User


class LocationClusterRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantLocationClusters)

    async def create_location_cluster(self, dto: CreateLocationClusterDetailRead) -> TenantLocationClusters:
        try:
            location = TenantLocationClusters(**dto.to_dict())
            await self.add_and_flush(location)

            return location
        except Exception as e:
            raise e
    
    async def update_location_cluster(self, location_cluster_id: int, dto: UpdateLocationClusterDetailRequestDto) -> TenantLocationClusters:
        try:
            location_cluster = await self.find_by('id', location_cluster_id)
            if not location_cluster:
                raise AppValidationError(
                    details={"location_cluster_id": f"Location Cluster with id {location_cluster_id} does not exist."}
                )
            for key, value in dto.to_dict(exclude_unset=True).items():
                setattr(location_cluster, key, value)
                
            location = await self.update_and_flush(location_cluster)
            
            return location
        except Exception as e:
            raise e
    
    async def duplicate_name_check(self, location_cluster_request_dto: CreateLocationClusterDetailRead) -> bool:
        query = select(TenantLocationClusters).where(
            func.lower(TenantLocationClusters.name) == func.lower(location_cluster_request_dto.name),
            TenantLocationClusters.tenant_entity_id == location_cluster_request_dto.tenant_entity_id
        )
        result = await self.execute_query(query)
        return bool(result)
        
        
    async def mark_as_inactive(self, cluster: TenantLocationClusters) -> CreateLocationClusterDetailRequestDto:
        
        if cluster.state == CreateCluster.DRAFT.value:
            cluster.is_deleted = True
        cluster.state = CreateCluster.INACTIVE.value
        updated_cluster = await self.update_columns(cluster)
        
        return CreateLocationClusterDetailRequestDto.model_validate(updated_cluster)
        
    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query.strip()}%" if search_query else "%"

        location_fields = [
            TenantLocationClusters.tenant_location
        ]

        location_conditions = [
            field.has(
                or_(
                    TenantLocation.display_name.ilike(search_term),
                    TenantLocation.unlo_code.ilike(search_term),
                    TenantLocation.country.has(
                    or_(
                        TenantLocation.display_name.ilike(search_term),
                        TenantLocation.unlo_code.ilike(search_term),
                        TenantLocation.country_code.ilike(search_term),
                    )
                ),
                )
            )
            for field in location_fields
        ]

        status_condition = TenantLocationClusters.state.ilike(search_term)
        name_condition = TenantLocationClusters.name.ilike(search_term)
        cluster_type_condition = TenantLocationClusters.cluster_type.ilike(search_term)
        cluster_location_type_condition = func.array_to_string(
            TenantLocationClusters.cluster_location_types, ' '
        ).ilike(search_term)

        tags_condition = func.array_to_string(
            TenantLocationClusters.tags, ' '
        ).ilike(search_term)
        status_condition = TenantLocationClusters.state.ilike(search_term)
        added_by_user_condition = TenantLocationClusters.added_by_user.has(
            or_(
                User.name.ilike(search_term)
            )
        )
        query = query.where(
            or_(
                cast(TenantLocationClusters.id, String).ilike(search_term),
                *location_conditions,
                status_condition,
                name_condition,
                cluster_type_condition,
                cluster_location_type_condition,
                tags_condition,
                added_by_user_condition
            )
        )

        return query
        
    @staticmethod
    def apply_country_id_filter(query: Select, country_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.country_id == country_id
            )
        )
        
    @staticmethod
    def apply_region_id_filter(query: Select, region_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.region_id == region_id
            )
        )
        
    @staticmethod
    def apply_locality_id_filter(query: Select, locality_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.locality_id == locality_id
            )
        )
        
    @staticmethod
    def apply_sub_region_id_filter(query: Select, sub_region_id: str) -> Select:
        return query.where(
            or_(
                TenantLocation.sub_region_id == sub_region_id
            )
        )
    @staticmethod
    def apply_cluster_id_filter(query: Select, cluster_id: int) -> Select:
        if cluster_id is None:
            return query

        subq = (
            select(TenantLocationMapping.child_location_id)
            .where(
                and_(
                    TenantLocationMapping.object_id == cluster_id,
                    TenantLocationMapping.state == CreateCluster.ACTIVE.value,
                )
            )
        )
        return query.where(TenantLocationMapping.child_location_id.in_(subq))
    
    @staticmethod
    def apply_addition_overlap_filter(query: Select, addition_overlap: dict[str, Any]) -> Select:
        start_date = addition_overlap["addition_start_date"]
        end_date = addition_overlap["addition_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(TenantLocationClusters.created_at, Date) <= end_date.date(),
            cast(TenantLocationClusters.created_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)
    