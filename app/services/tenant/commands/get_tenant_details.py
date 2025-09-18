from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant import Tenant

from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_entity_branch_repository import TenantEntityBranchRepository
from app.services.tenant.repositories.tenant_product_unit_repository import TenantProductUnitsRepository
from app.services.tenant.schemas.get_tenant_details_schema import (
    GetTenantDetailsRequest,
    GetTenantDetailsResponse, TenantDetailsWithEntities)
from app.services.tenant.schemas.tenant_entity import TenantEntityWithBranches
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchWithProductUnits

from app.core.error_handler import AppDatabaseError
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsWithDetails


class GetTenantDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_unit_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> GetTenantDetailsResponse:
        includes = []

        if self.request_dto.include_entities:
            includes.append("tenant_entities")

            if self.request_dto.include_branches:
                includes.append("tenant_entities.branches")
            if self.request_dto.include_product_seats:
                includes.append("tenant_entities.branches.product_units")
                includes.append("tenant_entities.branches.product_units.tenant_product_seat")
                includes.append("tenant_entities.branches.tenant_user_functional_mappings")

        tenant_repo = TenantRepository(self.db_session)

        tenant = await tenant_repo.get_associations_by_selectin(
            model=Tenant,
            filters={"id": self.request_dto.id},
            includes=includes
        )

        if not tenant:
            raise AppDatabaseError(f"Tenant with id {self.request_dto.id} not found")

        def map_product_unit(pu):
            if hasattr(pu, '__dict__'):
                pu_data = pu.__dict__.copy()
            else:
                pu_data = dict(pu)
            product_seat = getattr(pu, 'tenant_product_seat', None)
            if product_seat:
                if hasattr(product_seat, '__dict__'):
                    pu_data['tenant_product_seat'] = product_seat.__dict__.copy()
                else:
                    pu_data['tenant_product_seat'] = dict(product_seat)
            else:
                pu_data['tenant_product_seat'] = None
            return TenantProductUnitsWithDetails.model_validate(pu_data)

        def map_branch(branch, include_product_seats):
            data = branch.__dict__.copy()

            # Filter only active product units
            active_product_units = [pu for pu in getattr(branch, 'product_units', []) if getattr(pu, 'state', None) == 'active']

            data['product_units_count'] = len(active_product_units)
            data['functional_mappings_count'] = len(getattr(branch, 'tenant_user_functional_mappings', []))

            if include_product_seats:
                data['product_units'] = [map_product_unit(pu).model_dump() for pu in active_product_units]
            else:
                data['product_units'] = []
            return TenantEntityBranchWithProductUnits.model_validate(data)

        def map_entity(entity, include_branches, include_product_seats):
            data = entity.__dict__.copy()
            if include_branches:
                data['branches'] = [map_branch(branch, include_product_seats) for branch in
                                    getattr(entity, 'branches', [])]
            else:
                data['branches'] = []

            total_product_units = 0
            total_functional_mappings = 0

            for branch in getattr(entity, 'branches', []):
                active_product_units = [pu for pu in getattr(branch, 'product_units', []) if getattr(pu, 'state', None) == 'active']
                total_product_units += len(active_product_units)
            data['product_units_count'] = total_product_units
            data['functional_mappings_count'] = total_functional_mappings

            return TenantEntityWithBranches.model_validate(data)

        def map_tenant(tenant, include_entities, include_branches, include_product_seats):
            data = tenant.__dict__.copy()
            if include_entities:
                data['tenant_entities'] = [map_entity(entity, include_branches, include_product_seats) for entity in
                                           getattr(tenant, 'tenant_entities', [])]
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
