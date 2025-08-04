from starlette.requests import Request

from app.db.transaction import transaction
from app.services.containers.commands.create_tenant_container import CreateTenantContainer
from app.services.containers.container_api_router import ContainerApiRouter
from app.services.containers.schemas.create_tenant_container import (
    CreateTenantContainerRequest,
    CreateTenantContainerResponse,
)

router = ContainerApiRouter()


@router.post("/create_tenant_container", response_model=CreateTenantContainerResponse)
async def create_tenant_container(request: Request, request_dto: CreateTenantContainerRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateTenantContainer(request_dto=request_dto, db_session=db_session)
        return await command.run()
