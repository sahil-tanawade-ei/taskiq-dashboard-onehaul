from starlette.requests import Request

from app.services.containers.commands.get_tenant_container_types import GetTenantContainerTypes
from app.services.containers.container_api_router import ContainerApiRouter

router = ContainerApiRouter()


@router.get("/get_tenant_container_types", response_model=dict[str, list[str]])
async def get_tenant_container_types(request: Request):
    db_session = request.state.db_session
    command = GetTenantContainerTypes(db_session=db_session)
    container_types = await command.run()
    return {"data": container_types}
