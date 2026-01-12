from starlette.requests import Request

from app.db.transaction import transaction
from app.services.organization.commands.create_organization_stakeholder import (
    CreateOrganizationStakeholder,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_stakeholder import (
    CreateOrganizationStakeholderRequestDto,
    CreateOrganizationStakeholderResponseDto,
)

router = OrganizationApiRouter()


@router.post("/create_organization_stakeholder", response_model=CreateOrganizationStakeholderResponseDto)
async def create_organization_stakeholder(request: Request, request_dto: CreateOrganizationStakeholderRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)

    async with transaction(db_session):
        command = CreateOrganizationStakeholder(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id)
        result = await command.execute()
        return result

