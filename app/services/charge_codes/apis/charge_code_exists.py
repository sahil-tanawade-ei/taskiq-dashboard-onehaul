from fastapi import Query
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.charge_code_exists import ChargeCodeExists
from app.services.charge_codes.schemas.charge_code_exists_schema import (
    ChargeCodeExistsRequest,
    ChargeCodeExistsResponse,
)

router = ChargeCodeAPIRouter()


@router.get("/charge_code_exists", response_model=ChargeCodeExistsResponse)
async def charge_code_exists(request: Request, code: str = Query()):
    db_session = request.state.db_session

    async with transaction(db_session):
        dto = ChargeCodeExistsRequest(code=code)
        command = ChargeCodeExists(request_dto=dto, db_session=db_session)
        return await command.run()
