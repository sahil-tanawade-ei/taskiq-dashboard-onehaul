from starlette.requests import Request

from app.db.transaction import transaction
from app.services.organization.commands.update_organization_stakeholder import (
    UpdateOrganizationStakeholder,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.update_organization_stakeholder import (
    UpdateOrganizationStakeholderRequest,
    UpdateOrganizationStakeholderResponse,
)

router = OrganizationApiRouter()


@router.put("/update_organization_stakeholder", response_model=UpdateOrganizationStakeholderResponse)
async def update_organization_stakeholder(request: Request, request_dto: UpdateOrganizationStakeholderRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateOrganizationStakeholder(request_dto=request_dto, db_session=db_session)
        return await command.execute()

