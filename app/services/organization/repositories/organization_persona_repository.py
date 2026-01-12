import random
from datetime import datetime
from typing import Any

from sqlalchemy import Date, and_, cast, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from sqlalchemy.sql.selectable import Select

from app.constants.enums.organization_enums import (
    OrganizationPersonaState,
    OrganizationPersonaType,
    OrganizationStakeholderType,
)
from app.core.error_handler import AppDatabaseError, AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization import Organization
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.schemas.create_organization_persona import OrganizationPersonaCreate
from app.services.organization.schemas.organization_persona import (
    OrganizationPersonaRead,
)
from app.services.organization.schemas.update_organization_persona import (
    UpdateOrganizationPersonaRequestDto,
)


class OrganizationPersonaRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session, model=OrganizationPersona)

    async def create_organization_persona(self, dto: OrganizationPersonaCreate) -> OrganizationPersonaRead:
        try:
            organization_persona = OrganizationPersona(**dto.to_dict())
            organization_persona = await self.add_and_flush(organization_persona)
            return OrganizationPersonaRead.model_validate(organization_persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization persona", details={"error": str(e)})

    async def update_organization_persona(self, update_dto: UpdateOrganizationPersonaRequestDto) -> OrganizationPersonaRead:
        try:
            persona = await self.find_by_id(update_dto.id)
            if not persona:
                raise AppDatabaseError(message=f"Organization persona with id {update_dto.id} not found", details={})
            for key, value in update_dto.to_dict(exclude_unset=True, exclude={"id"}).items():
                setattr(persona, key, value)
            await self.db_session.flush()
            return OrganizationPersonaRead.model_validate(persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to update organization persona", details={"error": str(e)})

    async def generate_display_id(self, persona_type: OrganizationPersonaType) -> str:
        if persona_type == OrganizationPersonaType.BUYER.value:
            persona_prefix = "B"
        elif persona_type == OrganizationPersonaType.SELLER.value:
            persona_prefix = "S"
        else:
            raise AppValidationError(message="Invalid persona type", details={"persona_type": persona_type})

        random_number = random.randint(1000, 9999)
        display_id = f"ORG_{persona_prefix}_{random_number}"
        query = select(OrganizationPersona).where(OrganizationPersona.display_id == display_id)
        result = await self.db_session.execute(query)
        persona = result.scalar_one_or_none()
        if persona:
            return await self.generate_display_id(persona_type)
        return display_id

    async def get_organization_persona(self, organization_persona_id: int) -> OrganizationPersonaRead:
        query = select(OrganizationPersona).where(OrganizationPersona.id == organization_persona_id)
        result = await self.db_session.execute(query)
        organization_persona = result.scalar_one_or_none()
        if not organization_persona:
            raise AppDatabaseError(message=f"Organization persona with id {organization_persona_id} not found", details={})
        return OrganizationPersonaRead.model_validate(organization_persona)

    async def update_state(self, persona: OrganizationPersona, state: OrganizationPersonaState, blocked_reason: str | None = None) -> OrganizationPersonaRead:
        try:
            persona.state = state
            if blocked_reason and state == OrganizationPersonaState.BLOCKED.value:
                persona.blocked_reason = blocked_reason
            await self.db_session.flush()
            return OrganizationPersonaRead.model_validate(persona)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to update organization persona state",
                details={"error": str(e)}
            )

    async def find_persona_by_id_and_tenant(
        self, organization_persona_id: int, tenant_entity_id: int
    ) -> OrganizationPersona | None:
        """Find an active organization persona by id and tenant_entity_id."""
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == organization_persona_id,
            OrganizationPersona.tenant_entity_id == tenant_entity_id
        )
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        search_term = f"%{search_query}%"
        query = query.join(OrganizationPersona.organization)
        query = query.where(
            or_(
                OrganizationPersona.business_name.ilike(search_term),
                OrganizationPersona.display_id.ilike(search_term),
                Organization.legal_name.ilike(search_term),
            )
        )
        return query

    @staticmethod # For now we consider sales agent as account owner
    def apply_account_owner_filter(query: Select, account_owner: int | list[int]) -> Select:
        """Filter by stakeholder (sales agent) user_id"""
        if not account_owner:
            return query
        
        owner_ids = [account_owner] if isinstance(account_owner, int) else account_owner
        query = query.join(OrganizationPersona.organization_stakeholders)
        return query.where(
            and_(
                OrganizationStakeholder.stakeholder_id.in_(owner_ids),
                OrganizationStakeholder.stakeholder_type == OrganizationStakeholderType.SALES_AGENT.value,
            )
        ).distinct()

    @staticmethod
    def apply_registered_country_id_filter(query: Select, registered_country_id: int) -> Select:
        """Filter by registered country id"""
        if not registered_country_id:
            return query
        
        query = query.join(OrganizationPersona.organization)
        return query.where(Organization.country_id == registered_country_id)

    @staticmethod
    def apply_addition_overlap_filter(query: Select, addition_overlap: Any) -> Select:
        if hasattr(addition_overlap, 'addition_start_date'):
            start_date = addition_overlap.addition_start_date
            end_date = addition_overlap.addition_end_date
        else:
            start_date = addition_overlap["addition_start_date"]
            end_date = addition_overlap["addition_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(OrganizationPersona.created_at, Date) <= end_date.date(),
            cast(OrganizationPersona.created_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)

    @staticmethod
    def apply_updating_overlap_filter(query: Select, updating_overlap: Any) -> Select:
        if hasattr(updating_overlap, 'updating_start_date'):
            start_date = updating_overlap.updating_start_date
            end_date = updating_overlap.updating_end_date
        else:
            start_date = updating_overlap["updating_start_date"]
            end_date = updating_overlap["updating_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(OrganizationPersona.updated_at, Date) <= end_date.date(),
            cast(OrganizationPersona.updated_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)

