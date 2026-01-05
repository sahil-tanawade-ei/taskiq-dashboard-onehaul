from pydantic import EmailStr
from sqlalchemy import func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import Select

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import (
    TenantUserFunctionalMappingState,
    TenantUserLoginMethods,
    TenantUserOnboardingState,
    TenantUserState,
)
from app.core.error_handler import AppDatabaseError, AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.hooks.tenant_user_hooks import TenantUserHooks
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.models.tenant_product_unit import TenantProductUnit
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.models.user import User
from app.constants.enums.tenant_enums import TenantUserRoleState


class TenantUserRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=TenantUser)
        self.hook = TenantUserHooks(db_session=db_session)

    async def create_tenant_user(self, payload: TenantUserCreate) -> TenantUser:
        tenant_user_data = payload.to_dict()
        tenant_user_data["state"] = "active"
        tenant_user = TenantUser(**tenant_user_data)

        try:
            await self.add_and_flush(tenant_user)
            return tenant_user
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Error creating tenant user: {e!s}") from e

    async def mark_tenant_user_as_inactive(self, tenant_user: TenantUser) -> TenantUser:
        tenant_user.state = TenantUserState.INACTIVE.value

        try:
            self.db_session.add(tenant_user)
            await self.db_session.flush()
            return tenant_user
        except Exception as e:
            raise AppDatabaseError(f"Error marking tenant user as inactive: {e!s}") from e

    async def mark_onboarding_completed(self, tenant_user: TenantUser) -> TenantUser:
        tenant_user.onboarding_state = TenantUserOnboardingState.COMPLETED.value

        try:
            await self.add_and_flush(tenant_user)
            return tenant_user
        except Exception as e:
            raise AppDatabaseError(f"Error marking onboarding as completed: {e!s}") from e

    async def find_tenant_user_with_user(
            self, tenant_user_id: int | None = None, user_id: int | None = None, include_inactive: bool = False
    ) -> TenantUser:
        if tenant_user_id is None and user_id is None:
            raise AppValidationError("At least one of tenant_user_id or user_id must be provided")

        query = select(TenantUser).options(selectinload(TenantUser.user))

        if tenant_user_id is not None:
            query = query.where(TenantUser.id == tenant_user_id)
        else:
            query = query.join(TenantUser.user).where(User.id == user_id)

        if not include_inactive:
            query = query.where(TenantUser.state == TenantUserState.ACTIVE.value)

        result = await self.db_session.execute(query)

        return result.scalar_one_or_none()

    async def get_user_reporting_manager_ids(self, user_id: int, functional_mapping_id: int) -> list[int]:
        functional_mapping_query = select(TenantUserFunctionalMapping).where(
            TenantUserFunctionalMapping.id == functional_mapping_id,
            TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
        )
        functional_mapping_result = await self.db_session.execute(functional_mapping_query)
        functional_mapping = functional_mapping_result.scalar_one_or_none()

        if not functional_mapping:
            return []

        tenant_entity_id = functional_mapping.tenant_entity_id
        tenant_entity_branch_id = functional_mapping.tenant_entity_branch_id
        tenant_product_unit_id = functional_mapping.tenant_product_unit_id

        # Use a set to track visited user_ids to prevent infinite loops
        visited = set()
        result_ids = set()

        async def _recursive_get_managers(current_user_id: int):
            # If a user is already visited, stop
            if current_user_id in visited:
                return

            visited.add(current_user_id)

            # Get user roles with the matching criteria
            role_query = select(TenantUserRole).where(
                TenantUserRole.user_id == current_user_id,
                TenantUserRole.tenant_entity_id == tenant_entity_id,
                TenantUserRole.tenant_entity_branch_id == tenant_entity_branch_id,
                TenantUserRole.tenant_product_unit_id == tenant_product_unit_id,
                TenantUserRole.state == TenantUserRoleState.ACTIVE.value
            )
            roles_result = await self.db_session.execute(role_query)
            roles = roles_result.scalars().all()

            # Get reporting_manager_ids from all roles
            reporting_manager_ids = []
            for role in roles:
                if role.reporting_manager_id is not None:
                    # Base condition: if user_id == reporting_manager_id, stop
                    if role.reporting_manager_id == current_user_id:
                        continue
                    reporting_manager_ids.append(role.reporting_manager_id)
                    result_ids.add(role.reporting_manager_id)

            # Recursively process each reporting manager
            for rm_id in reporting_manager_ids:
                await _recursive_get_managers(rm_id)

        # First Call to the recursive function
        await _recursive_get_managers(user_id)

        return list(result_ids)

    @staticmethod
    def apply_email_filter(query: Select, email: EmailStr | list[EmailStr]) -> Select:
        emails = [email] if not isinstance(email, list) else email

        return query.join(TenantUser.user).where(User.email.in_(emails))

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.join(TenantUser.user).where(
            or_(
                User.name.ilike(f"%{search_query}%"),
                User.email.ilike(f"%{search_query}%"),
                func.concat(User.primary_mobile_country_code, User.primary_mobile_number).ilike(f"%{search_query}%")
            )
        )

    @staticmethod
    def apply_allowed_login_methods_filter(
            query: Select, allowed_login_methods: list[TenantUserLoginMethods] | TenantUserLoginMethods
    ) -> Select:

        if isinstance(allowed_login_methods, str):
            allowed_login_methods = [allowed_login_methods]

        method_values = [method for method in allowed_login_methods]
        return query.where(TenantUser.allowed_login_methods.contains(method_values))

    @staticmethod
    def apply_allowed_platform_modes_filter(
            query: Select, allowed_platform_modes: list[PlatformModes] | PlatformModes
    ) -> Select:
        if isinstance(allowed_platform_modes, str):
            allowed_platform_modes = [allowed_platform_modes]

        method_values = [method for method in allowed_platform_modes]
        return query.where(TenantUser.allowed_platform_modes.contains(method_values))

    @staticmethod
    def apply_tenant_entity_id_filter(query: Select, tenant_entity_id: int) -> Select:
        return query.join(TenantUser.tenant_user_functional_mappings).where(
            TenantUser.tenant_user_functional_mappings.any(
                tenant_entity_id=int(tenant_entity_id),
                state=TenantUserFunctionalMappingState.ACTIVE.value,
            )
        )
