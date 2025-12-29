from starlette.requests import Request

from app.db.transaction import transaction
from app.services.organization.commands.update_organization_user import UpdateOrganizationUser
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.update_organization_user import (
    UpdateOrganizationUserRequest,
    UpdateOrganizationUserResponse,
)

router = OrganizationApiRouter()


@router.put("/update_organization_user", response_model=UpdateOrganizationUserResponse)
async def update_organization_user(request: Request, request_dto: UpdateOrganizationUserRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = UpdateOrganizationUser(request_dto=request_dto, db_session=db_session)
        return await command.execute()

