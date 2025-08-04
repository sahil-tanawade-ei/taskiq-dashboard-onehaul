from starlette.requests import Request

from app.db.transaction import transaction
from app.services.operators.commands.import_operators_from_utility import ImportOperatorsFromUtility
from app.services.operators.operator_api_router import OperatorApiRouter
from app.services.operators.schemas.import_operators_from_utility import (
    ImportOperatorsFromUtilityResponse,
)

router = OperatorApiRouter()


@router.post("/import_operators", response_model=ImportOperatorsFromUtilityResponse)
async def import_operators_from_utility(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ImportOperatorsFromUtility(db_session=db_session)
        return await command.run()
