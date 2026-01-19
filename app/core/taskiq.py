import importlib
from app.tkq import broker
from app.db.primary_db.engine import get_primary_db_session
from app.core.request_context import store_context_headers, clear_context_headers


@broker.task
async def run_command_task(module_path: str, class_name: str, data: dict, **kwargs):
    module = importlib.import_module(module_path)
    command_class = getattr(module, class_name)

    context = data.pop('_context', {})

    try:
        if context:
            store_context_headers(context)

        async with get_primary_db_session(x_tenant=context.get('x-tenant')) as session:
            dto_type = command_class.get_request_dto_type()

            if dto_type:
                request_dto = dto_type.model_validate(data)
                command = command_class(db_session=session, request_dto=request_dto)
            else:
                command = command_class(db_session=session)

            result = await command.run()
            return result

    finally:
        clear_context_headers()