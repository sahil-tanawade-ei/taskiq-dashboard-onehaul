from starlette.requests import Request

from app.db.transaction import transaction
from app.services.organization.commands.deactivate_organization_user import (
    DeactivateOrganizationUser,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.deactivate_organization_user import (
    DeactivateOrganizationUserRequest,
    DeactivateOrganizationUserResponse,
)

router = OrganizationApiRouter()


@router.post("/deactivate_organization_user", response_model=DeactivateOrganizationUserResponse)
async def deactivate_organization_user(request: Request, request_dto: DeactivateOrganizationUserRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = DeactivateOrganizationUser(request_dto=request_dto, db_session=db_session)
        return await command.execute()

