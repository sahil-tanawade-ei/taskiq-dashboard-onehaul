from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant import Tenant

from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.repositories.tenant_product_mapping_repository import TenantProductSeatMappingRepository
from app.services.tenant.schemas.get_tenant_details_schema import (
    GetTenantDetailsRequest,
    GetTenantDetailsResponse, TenantDetailsWithEntities)
from app.services.tenant.schemas.tenant_entity import TenantEntityWithBranches
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchWithProductUnits
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingWithDetails

from app.core.error_handler import AppDatabaseError
from app.services.tenant.repositories.tenant_repository import TenantRepository


class GetTenantDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_seat_mapping_repo = TenantProductSeatMappingRepository(db_session=db_session)

    async def execute(self) -> GetTenantDetailsResponse:
        includes = []

        # if self.request_dto.include_product_seat_counts:
        #     includes.append("product_seat_mappings")
        #
        # if self.request_dto.include_functional_mapping_counts:
        #     includes.append("tenant_user_functional_mappings")

        if self.request_dto.include_entities:
            includes.append("tenant_entities")

            #includes.append("tenant_entities.country")  # Include country for tenant entities

            if self.request_dto.include_branches:
                includes.append("tenant_entities.branches")
            if self.request_dto.include_product_seats:
                includes.append("tenant_entities.branches.product_seat_mappings")
                includes.append("tenant_entities.branches.product_seat_mappings.tenant_product_seat")
                includes.append("tenant_entities.branches.tenant_user_functional_mappings")

        tenant_repo = TenantRepository(self.db_session)

        tenant = await tenant_repo.get_associations_by_selectin(
            model=Tenant,
            filters={"id": self.request_dto.id},
            includes=includes
        )

        if not tenant:
            raise AppDatabaseError(f"Tenant with id {self.request_dto.id} not found")

        def map_product_seat_mapping(psm):
            if hasattr(psm, '__dict__'):
                psm_data = psm.__dict__.copy()
            else:
                psm_data = dict(psm)
            product_seat = getattr(psm, 'tenant_product_seat', None)
            if product_seat:
                if hasattr(product_seat, '__dict__'):
                    psm_data['tenant_product_seat'] = product_seat.__dict__.copy()
                else:
                    psm_data['tenant_product_seat'] = dict(product_seat)
            else:
                psm_data['tenant_product_seat'] = None
            return TenantProductSeatMappingWithDetails.model_validate(psm_data)

        def map_branch(branch, include_product_seats):
            data = branch.__dict__.copy()

            data['product_seat_mappings_count'] = len(getattr(branch, 'product_seat_mappings', []))
            data['tenant_user_functional_mappings_count'] = len(getattr(branch, 'tenant_user_functional_mappings', []))

            if include_product_seats:
                data['product_seat_mappings'] = [map_product_seat_mapping(psm).model_dump() for psm in getattr(branch, 'product_seat_mappings', [])]
            else:
                data['product_seat_mappings'] = []
            return TenantEntityBranchWithProductUnits.model_validate(data)

        def map_entity(entity, include_branches, include_product_seats):
            data = entity.__dict__.copy()
            if include_branches:
                data['branches'] = [map_branch(branch, include_product_seats) for branch in getattr(entity, 'branches', [])]
            else:
                data['branches'] = []
            return TenantEntityWithBranches.model_validate(data)

            total_product_seat_mappings = 0
            total_functional_mappings = 0

            for branch in getattr(entity, 'branches', []):
                total_product_seat_mappings += len(getattr(branch, 'product_seat_mappings', []))
                total_functional_mappings += len(getattr(branch, 'tenant_user_functional_mappings', []))

            data['product_seat_mappings_count'] = total_product_seat_mappings
            data['tenant_user_functional_mappings_count'] = total_functional_mappings


        def map_tenant(tenant, include_entities, include_branches, include_product_seats):
            data = tenant.__dict__.copy()
            if include_entities:
                data['tenant_entities'] = [map_entity(entity, include_branches, include_product_seats) for entity in getattr(tenant, 'tenant_entities', [])]
            else:
                data['tenant_entities'] = []
            return TenantDetailsWithEntities.model_validate(data)

        tenant_schema = map_tenant(
            tenant,
            self.request_dto.include_entities,
            self.request_dto.include_branches,
            self.request_dto.include_product_seats
        )
        return GetTenantDetailsResponse(tenant=tenant_schema)
