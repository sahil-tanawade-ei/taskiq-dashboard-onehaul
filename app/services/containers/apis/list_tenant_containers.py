from starlette.requests import Request

from app.services.containers.commands.list_tenant_containers import ListTenantContainers
from app.services.containers.container_api_router import ContainerApiRouter
from app.services.containers.schemas.list_tenant_containers import (
    ListTenantContainersRequestDto,
    ListTenantContainersResponseDto,
)

router = ContainerApiRouter()


@router.post("/list_tenant_containers", response_model=ListTenantContainersResponseDto)
async def list_tenant_containers(request: Request, request_dto: ListTenantContainersRequestDto):
    db_session = request.state.db_session

    command = ListTenantContainers(request_dto=request_dto, db_session=db_session)
    return await command.run()
