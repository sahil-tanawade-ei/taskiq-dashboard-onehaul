from starlette.requests import Request

from app.db.transaction import transaction
from app.services.organization.commands.create_organization_user import CreateOrganizationUser
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_user import (
    CreateOrganizationUserRequest,
    CreateOrganizationUserResponse,
)

router = OrganizationApiRouter()


@router.post("/create_organization_user", response_model=CreateOrganizationUserResponse)
async def create_organization_user(request: Request, request_dto: CreateOrganizationUserRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateOrganizationUser(
            request_dto=request_dto, db_session=db_session, request=request
        )
        return await command.run()
