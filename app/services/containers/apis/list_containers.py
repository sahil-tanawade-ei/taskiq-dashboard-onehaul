from utility_app.services.containers.commands.list_containers import ListContainers
from utility_app.services.containers.schemas.list_containers import ListContainersResponseDto, ListContainersRequestDto

from app.services.containers.container_api_router import ContainerApiRouter

router = ContainerApiRouter()


@router.post("/list_containers", response_model=ListContainersResponseDto)
async def list_containers(request_dto: ListContainersRequestDto):
    return await ListContainers(request_dto).run()
