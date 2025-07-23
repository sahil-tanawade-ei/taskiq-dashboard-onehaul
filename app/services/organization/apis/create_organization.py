from starlette.requests import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.organization.schemas.create_organization import CreateOrganizationRequestDto, CreateOrganizationResponseDto
from app.services.organization.commands.create_organization import  CreateOrganization
# ======= Api Endpoint =======

router = AuthApiRouter()

@router.post("/create_organization", response_model= CreateOrganizationResponseDto)
async def create_organization(request: Request, request_dto: CreateOrganizationRequestDto):
    db_session = request.state.db_session

    async with transaction(db_session):
        create_organization = CreateOrganization(request = request_dto, db_session = db_session)
        response = await create_organization.execute()
        return response