from utility_app.services.containers.commands.search_typesense_containers import (
    SearchTypesenseContainers,
)
from utility_app.services.containers.schemas.search_typesense_containers import (
    SearchTypeSenseContainersRequest,
    SearchTypeSenseContainersResponse,
)

from app.services.containers.container_api_router import ContainerApiRouter

router = ContainerApiRouter()

@router.post('/search_typesense_containers', response_model=SearchTypeSenseContainersResponse)
def search_typesense_containers(request_dto: SearchTypeSenseContainersRequest):
    return SearchTypesenseContainers(request_dto).run()
