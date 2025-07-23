from utility_app.services.operators.commands.list_operators import ListOperators
from utility_app.services.operators.schemas.list_operators import ListOperatorsResponseDto, ListOperatorsRequestDto

from app.services.operators.operator_api_router import OperatorApiRouter

router = OperatorApiRouter()


@router.post("/list_operators", response_model=ListOperatorsResponseDto)
async def list_operators(request_dto: ListOperatorsRequestDto):
    return await ListOperators(request_dto).run()
