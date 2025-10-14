from email.encoders import encode_noop

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant import Tenant
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.get_tenant_details_schema import (
    GetTenantDetailsRequest,
    GetTenantDetailsResponse,
    TenantDetailsWithEntities,
)
from app.services.tenant.schemas.tenant_entity import TenantEntityWithBranches
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchWithProductUnits
from app.services.tenant.schemas.tenant_product_units_schema import TenantProductUnitsWithDetails
from app.constants.enums.tenant_enums import TenantEntityBranchState, TenantProductSeatMappingState, TenantEntityState, \
    TenantProductUnitState, TenantState, TenantUserFunctionalMappingState


class GetTenantDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)
        self.tenant_product_unit_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> GetTenantDetailsResponse:

        includes = self._build_includes()
        tenant = await self._fetch_tenant_with_associations(includes)

        if not tenant:
            raise AppDatabaseError(f"Tenant with id {self.request_dto.id} not found")

        tenant_schema = self._map_tenant_to_schema(tenant)
        return GetTenantDetailsResponse(tenant=tenant_schema)

    def _build_includes(self) -> list[str]:
        includes = []

        if self.request_dto.include_entities:
            includes.append("tenant_entities")

            if self.request_dto.include_branches:
                includes.append("tenant_entities.branches")
                includes.append("tenant_entities.product_seat_mappings")
                includes.append("tenant_entities.tenant_user_functional_mappings")

            if self.request_dto.include_product_seats:
                includes.extend([
                    "tenant_entities.branches.product_units",
                    "tenant_entities.branches.product_units.tenant_product_seat"
                ])

        return includes

    async def _fetch_tenant_with_associations(self, includes: list[str]) -> Tenant:
        tenant_repo = TenantRepository(self.db_session)
        return await tenant_repo.get_associations_by_selectin(
            model=Tenant,
            filters={"id": self.request_dto.id},
            includes=includes
        )

    def _map_product_unit_to_schema(self, product_unit, entity=None, branch=None) -> TenantProductUnitsWithDetails:
        if hasattr(product_unit, '__dict__'):
            pu_data = product_unit.__dict__.copy()
        else:
            pu_data = dict(product_unit)

        product_seat = getattr(product_unit, 'tenant_product_seat', None)
        if product_seat:
            if hasattr(product_seat, '__dict__'):
                pu_data['tenant_product_seat'] = product_seat.__dict__.copy()
            else:
                pu_data['tenant_product_seat'] = dict(product_seat)
        else:
            pu_data['tenant_product_seat'] = None

        functional_mappings_count = 0
        if entity and branch:
            all_functional_mappings = getattr(entity, 'tenant_user_functional_mappings', [])
            functional_mappings_count = len([
                mapping for mapping in all_functional_mappings
                if getattr(mapping, 'state', None) == TenantUserFunctionalMappingState.ACTIVE.value and
                   getattr(mapping, 'tenant_entity_id', None) == getattr(entity, 'id', None) and
                   getattr(mapping, 'tenant_entity_branch_id', None) == getattr(branch, 'id', None) and
                   getattr(mapping, 'tenant_product_unit_id', None) == getattr(product_unit, 'id', None)
            ])
        pu_data['functional_mappings_count'] = functional_mappings_count

        return TenantProductUnitsWithDetails.model_validate(pu_data)

    def _get_active_product_units(self, branch) -> list:
        return [pu for pu in getattr(branch, 'product_units', [])
                if getattr(pu, 'state', None) == TenantProductUnitState.ACTIVE.value]

    def _map_branch_to_schema(self, entity, branch, include_product_seats: bool) -> TenantEntityBranchWithProductUnits:
        data = branch.__dict__.copy()

        branch_product_seat_mappings = []
        product_seat_mappings = getattr(entity, 'product_seat_mappings', [])
        for mapping in product_seat_mappings:
            if (
                    getattr(mapping, 'state', None) == TenantProductSeatMappingState.ACTIVE.value and
                    getattr(mapping, 'hierarchy_type', None) == 'tenant_entity_branch' and
                    getattr(mapping, 'tenant_entity_branch_id', None) == getattr(branch, 'id', None)
            ):
                branch_product_seat_mappings.append(mapping)

        data['product_seat_mappings'] = branch_product_seat_mappings

        if include_product_seats:
            active_product_units = self._get_active_product_units(branch)
            data['product_units'] = [
                self._map_product_unit_to_schema(pu, entity, branch).model_dump()
                for pu in active_product_units
            ]
        else:
            data['product_units'] = []

        if data['product_seat_mappings']:
            tenant_product_seat_ids = [unit['tenant_product_seat_id'] for unit in data['product_units']]

            for seat in data['product_seat_mappings']:
                if seat.tenant_product_seat_id in tenant_product_seat_ids:
                    seat.is_item_in_used = True

        active_product_seat_mappings_count = self._count_active_branch_product_seat_mappings(entity, branch)
        active_functional_mappings_count = self._count_active_branch_functional_mappings(entity, branch)

        data['product_seat_mappings_count'] = active_product_seat_mappings_count
        data['functional_mappings_count'] = active_functional_mappings_count

        return TenantEntityBranchWithProductUnits.model_validate(data)

    def _count_active_branch_product_seat_mappings(self, entity, branch) -> int:
        product_seat_mappings = getattr(entity, 'product_seat_mappings', [])

        active_branch_mappings = [
            mapping for mapping in product_seat_mappings
            if getattr(mapping, 'state', None) == TenantProductSeatMappingState.ACTIVE.value and
               getattr(mapping, 'hierarchy_type', None) == 'tenant_entity_branch' and
               getattr(mapping, 'tenant_entity_branch_id', None) == branch.id
        ]

        return len(active_branch_mappings)

    def _count_active_branch_functional_mappings(self, entity, branch) -> int:
        functional_mappings = getattr(entity, 'tenant_user_functional_mappings', [])

        active_functional_mappings = [
            mapping for mapping in functional_mappings
            if getattr(mapping, 'state', None) == TenantUserFunctionalMappingState.ACTIVE.value and
               getattr(mapping, 'tenant_product_unit_id', None) is not None and
               getattr(mapping, 'tenant_entity_branch_id', None) == branch.id
        ]

        return len(active_functional_mappings)

    def _map_entity_to_schema(self, entity, include_branches: bool,
                              include_product_seats: bool) -> TenantEntityWithBranches:
        data = entity.__dict__.copy()

        if include_branches:
            # Order branches by created_at ascending (latest last)
            branches = [branch for branch in getattr(entity, 'branches', []) if getattr(branch, 'state', None) == TenantEntityBranchState.ACTIVE.value]
            branches = sorted(branches, key=lambda x: x.created_at)
            data['branches'] = [
                self._map_branch_to_schema(entity, branch, include_product_seats)
                for branch in branches
            ]
        else:
            data['branches'] = []

        product_seat_mappings_ids = []

        if data['branches']:
            for branch in data['branches']:
                if branch.product_seat_mappings:
                    for seat in branch.product_seat_mappings:
                        product_seat_mappings_ids.append(seat.tenant_product_seat_id)

        product_seat_mappings = getattr(entity, 'product_seat_mappings', None)

        if product_seat_mappings:
            filtered_product_seat_mappings = []
            for psm in product_seat_mappings:
                if (
                        getattr(psm, 'state', None) == TenantProductSeatMappingState.ACTIVE.value and
                        getattr(psm, 'hierarchy_type', None) == 'tenant_entity'
                ):
                    if psm.tenant_product_seat_id in product_seat_mappings_ids:
                        psm.is_item_in_used = True
                    filtered_product_seat_mappings.append(psm)

            data['product_seat_mappings'] = filtered_product_seat_mappings

        active_product_seat_mappings_count = self._count_active_entity_product_seat_mappings(entity)
        active_functional_mappings_count = self._count_active_entity_functional_mappings(entity)

        data['product_seat_mappings_count'] = active_product_seat_mappings_count
        data['functional_mappings_count'] = active_functional_mappings_count

        return TenantEntityWithBranches.model_validate(data)

    def _count_active_entity_product_seat_mappings(self, entity) -> int:
        product_seat_mappings = getattr(entity, 'product_seat_mappings', [])

        active_entity_mappings = [
            mapping for mapping in product_seat_mappings
            if getattr(mapping, 'state', None) == TenantEntityState.ACTIVE.value and
               getattr(mapping, 'hierarchy_type', None) == 'tenant_entity'
        ]

        return len(active_entity_mappings)

    def _count_active_entity_functional_mappings(self, entity) -> int:
        functional_mappings = getattr(entity, 'tenant_user_functional_mappings', [])

        active_functional_mappings = [
            mapping for mapping in functional_mappings
            if getattr(mapping, 'state', None) == TenantUserFunctionalMappingState.ACTIVE.value and
               getattr(mapping, 'tenant_product_unit_id', None) is not None
        ]

        return len(active_functional_mappings)

    def _map_tenant_to_schema(self, tenant) -> TenantDetailsWithEntities:
        data = tenant.__dict__.copy()

        if self.request_dto.include_entities:
            # Order tenant_entities by created_at ascending (latest last)
            tenant_entities = [entity for entity in getattr(tenant, 'tenant_entities', []) if getattr(entity, 'state', None) == TenantEntityState.ACTIVE.value]
            tenant_entities = sorted(tenant_entities, key=lambda x: x.created_at)
            data['tenant_entities'] = [
                self._map_entity_to_schema(
                    entity,
                    self.request_dto.include_branches,
                    self.request_dto.include_product_seats
                )
                for entity in tenant_entities
            ]
        else:
            data['tenant_entities'] = []

        return TenantDetailsWithEntities.model_validate(data)
