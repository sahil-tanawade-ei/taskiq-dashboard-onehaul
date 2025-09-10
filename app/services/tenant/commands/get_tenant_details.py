from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant import Tenant
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.repositories.tenant_product_mapping_repository import TenantProductSeatMappingRepository
from app.services.tenant.repositories.tenant_address_mapping_repository import TenantAddressMappingRepository
from app.services.tenant.schemas.get_tenant_details_schema import (
    GetTenantDetailsRequest,
    GetTenantDetailsResponse,
    TenantEntityWithDetails,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingReadSummary
from app.services.tenant.schemas.tenant_address_mapping_schema import TenantAddressMappingReadSummary
from app.core.error_handler import AppDatabaseError


class GetTenantDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)
        self.tenant_address_mapping_repo = TenantAddressMappingRepository(db_session=db_session)

    async def execute(self) -> GetTenantDetailsResponse:
        # Step 1: Fetch the main tenant
        tenant_query = select(Tenant).where(Tenant.id == self.request_dto.id)
        tenant_result = await self.db_session.execute(tenant_query)
        tenant = tenant_result.scalars().first()

        if not tenant:
            raise AppDatabaseError(f"Tenant with id {self.request_dto.id} not found")

        # Initialize response data
        response_data = {
            "id": tenant.id,
            "tenant_name": tenant.tenant_name,
            "domain": tenant.domain,
            "subdomain": tenant.subdomain,
            "logo_url": tenant.logo_url,
            "state": tenant.state,
            "entities": [],
            "address_mappings": []
        }

        # Step 2: Fetch entities if requested
        if self.request_dto.include_entities:
            # Query entities by tenant_id
            entity_query = select(TenantEntity).where(TenantEntity.tenant_id == tenant.id)
            entity_result = await self.db_session.execute(entity_query)
            entities = entity_result.scalars().all()

            for entity in entities:
                entity_data = TenantEntityWithDetails.model_validate(entity)

                # Step 3: Fetch branches for each entity if requested
                if self.request_dto.include_branches:
                    branches = await self.tenant_entity_branch_repo.find_branches_by_entity(entity.id)
                    entity_data.branches = [
                        TenantEntityBranchReadSummary.model_validate(branch)
                        for branch in branches
                    ]

                # Step 4: Fetch product seat mappings for each entity if requested
                if self.request_dto.include_product_seats:
                    product_mappings = await self.tenant_product_seat_mapping_repo.find_mappings_by_entity(entity.id)
                    entity_data.product_seat_mappings = [
                        TenantProductSeatMappingReadSummary.model_validate(mapping)
                        for mapping in product_mappings
                    ]

                response_data["entities"].append(entity_data)

        # Step 5: Fetch address mappings if requested
        if self.request_dto.include_address:
            address_mappings = await self.tenant_address_mapping_repo.find_mappings_by_tenant(tenant.id)
            response_data["address_mappings"] = [
                TenantAddressMappingReadSummary.model_validate(mapping)
                for mapping in address_mappings
            ]

        return GetTenantDetailsResponse.model_validate(response_data)
