from starlette.requests import Request

from app.db.transaction import transaction
from app.services.containers.commands.import_containers_from_utility import (
    ImportContainersFromUtility,
)
from app.services.containers.container_api_router import ContainerApiRouter
from app.services.containers.schemas.import_containers_from_utility import (
    ImportContainersFromUtilityResponse,
)

router = ContainerApiRouter()


@router.post("/import_containers", response_model=ImportContainersFromUtilityResponse)
async def import_containers_from_utility(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ImportContainersFromUtility(db_session=db_session)
        return await command.run()
