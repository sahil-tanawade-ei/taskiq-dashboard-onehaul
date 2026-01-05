from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.constants.enums.tenant_enums import (
    TenantUserFunctionalMappingState,
    TenantUserRoleState,
    TenantUserState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.product_seat.models.tenant_product_seat import TenantProductSeat
from app.services.product_seat.repositories.tenant_product_seat_repository import (
    TenantProductSeatRepository,
)
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.list_tenant_user_functional_mappings import (
    DirectFilterFields,
    IndirectFilterFields,
    ListTenantUserFunctionalMappingsRequestDto,
    ListTenantUserFunctionalMappingsResponseDto,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingWithEntityRead,
)


class ListTenantUserFunctionalMappings(AsyncBaseCommand):
    def __init__(self, request_dto: ListTenantUserFunctionalMappingsRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.product_seat_repo = TenantProductSeatRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> ListTenantUserFunctionalMappingsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        role_function = self.request_dto.function_type

        join_condition = and_(
            TenantUserRole.tenant_user_id == TenantUserFunctionalMapping.tenant_user_id,
            TenantUserRole.tenant_entity_id == TenantUserFunctionalMapping.tenant_entity_id,
            or_(
                TenantUserRole.tenant_entity_branch_id == TenantUserFunctionalMapping.tenant_entity_branch_id,
                and_(
                    TenantUserRole.tenant_entity_branch_id.is_(None),
                    TenantUserFunctionalMapping.tenant_entity_branch_id.is_(None),
                ),
            ),
            or_(
                TenantUserRole.tenant_product_unit_id == TenantUserFunctionalMapping.tenant_product_unit_id,
                and_(
                    TenantUserRole.tenant_product_unit_id.is_(None),
                    TenantUserFunctionalMapping.tenant_product_unit_id.is_(None),
                ),
            ),
    )

        query = (
            select(
                TenantUserFunctionalMapping,
                func.array_agg(func.distinct(TenantUserRole.reporting_manager_id)).label("reporting_manager_ids")
            )
            .join(TenantUserRole, join_condition)
            .options(selectinload(TenantUserFunctionalMapping.tenant_product_unit))
            .options(selectinload(TenantUserFunctionalMapping.tenant_entity))
            .options(selectinload(TenantUserFunctionalMapping.tenant_entity_branch))
            .options(
                selectinload(TenantUserFunctionalMapping.tenant_user)
                .selectinload(TenantUser.user)
            )
            .where(
                TenantUserRole.role_function == role_function,
                TenantUserRole.state == TenantUserRoleState.ACTIVE.value,
                TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value,
                TenantUserFunctionalMapping.tenant_entity_id == self.tenant_entity_id
            )
        )

        query = self.functional_mapping_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.functional_mapping_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self._get_total_count(query)

        query = query.group_by(TenantUserFunctionalMapping.id)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.functional_mapping_repo.apply_sorting(query, sort_by, sort_order)

        results = await self.functional_mapping_repo.execute_query_all(query=query)

        functional_mappings = await self._attach_reporting_managers(results)

        functional_mappings = await self._attach_service_types(functional_mappings)

        return ListTenantUserFunctionalMappingsResponseDto(
            data=[
                TenantUserFunctionalMappingWithEntityRead.model_validate(m).model_dump(
                    exclude={"tenant_entity_branch_id", "tenant_product_unit_id", "tenant_user_id", "tenant_entity_id", "tenant_id"}
                )
                for m in functional_mappings
            ],
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    async def _get_total_count(self, query):
        count_query = query.with_only_columns(func.count(func.distinct(TenantUserFunctionalMapping.id)))
        count_result = await self.db_session.execute(count_query)
        return count_result.scalar() or 0

    async def _attach_reporting_managers(self, results):
        reporting_manager_user_ids = set()

        functional_mappings = []
        for row in results:
            mapping = row[0]  # TenantUserFunctionalMapping
            reporting_manager_ids = row[1] if row[1] is not None else []  # array of reporting_manager_ids
            reporting_manager_ids = [rm_id for rm_id in reporting_manager_ids if rm_id is not None]
            
            mapping.reporting_manager_ids = reporting_manager_ids
            functional_mappings.append(mapping)
            
            reporting_manager_user_ids.update(reporting_manager_ids)

        tenant_users_map = {}
        if reporting_manager_user_ids:
            tenant_id = functional_mappings[0].tenant_id if functional_mappings else None

            if tenant_id:
                tenant_users = await self.tenant_user_repo.execute_query(
                    select(TenantUser)
                    .options(selectinload(TenantUser.user))
                    .where(
                        TenantUser.user_id.in_(reporting_manager_user_ids),
                        TenantUser.tenant_id == tenant_id,
                        TenantUser.state == TenantUserState.ACTIVE.value,
                    )
                )

                tenant_users_map = {tu.user_id: tu for tu in tenant_users}

        for mapping in functional_mappings:
            mapping.reporting_managers = [
                tenant_users_map[rm_id] for rm_id in mapping.reporting_manager_ids
                if rm_id in tenant_users_map
            ]

        return functional_mappings

    async def _attach_service_types(self, functional_mappings):
        product_seat_ids = set()
        product_unit_to_seat_map = {}
        
        for mapping in functional_mappings:
            if mapping.tenant_product_unit and mapping.tenant_product_unit.tenant_product_seat_id:
                product_seat_id = mapping.tenant_product_unit.tenant_product_seat_id
                product_seat_ids.add(product_seat_id)
                if mapping.tenant_product_unit_id:
                    product_unit_to_seat_map[mapping.tenant_product_unit_id] = product_seat_id

        product_seats_map = {}
        if product_seat_ids:
            product_seats = await self.product_seat_repo.execute_query(
                select(TenantProductSeat).where(
                    TenantProductSeat.id.in_(product_seat_ids)
                )
            )
            product_seats_map = {seat.id: seat for seat in product_seats}

        for mapping in functional_mappings:
            service_types = []
            if mapping.tenant_product_unit_id and mapping.tenant_product_unit_id in product_unit_to_seat_map:
                product_seat_id = product_unit_to_seat_map[mapping.tenant_product_unit_id]
                if product_seat_id in product_seats_map:
                    product_seat = product_seats_map[product_seat_id]
                    if hasattr(product_seat, 'service_type') and product_seat.service_type:
                        service_types.append(product_seat.service_type)
                    elif product_seat.name:
                        service_types.append(product_seat.name)
            
            mapping.service_types = service_types

        return functional_mappings