from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona


class CreateTenantOrganizationLink(AsyncBaseCommand):
    def __init__(self, request_dto: dict, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)

    async def execute(self):
        # request_dto keys expected:
        # organization_id, persona_id, tenant_entity_id, business_name, business_type
        persona_id = self.request_dto.get("persona_id")
        if not persona_id:
            raise ValueError("persona_id is required in request_dto")
        
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == persona_id
        )
        result = await self.db_session.execute(query)
        persona = result.scalar_one_or_none()
        
        if persona:
            # Update the persona with tenant_entity_id and business details
            persona.tenant_entity_id = self.request_dto.get("tenant_entity_id")
            persona.business_name = self.request_dto.get("business_name")
            persona.business_type = self.request_dto.get("business_type")
            await self.db_session.flush()
            return persona
        
        # If persona doesn't exist, this is an error case
        raise ValueError(f"Organization persona not found for persona_id: {persona_id}")


