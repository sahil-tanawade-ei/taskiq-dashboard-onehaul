import importlib
from app.tkq import brokers
from app.db.primary_db.engine import get_primary_db_session
from app.core.request_context import store_context_headers, clear_context_headers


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



DEFAULT_TASK_NAME = "run_command_task"
registered_tasks: dict[str, object] = {}


def _register_task_for_broker(queue_name: str, broker_instance):
    @broker_instance.task(
        task_name=DEFAULT_TASK_NAME,
        labels={
            "task_type": "command",
            "queue": queue_name,
        }
    )
    async def task_wrapper(module_path: str, class_name: str, data: dict, **kwargs):
        return await run_command_task(module_path, class_name, data, **kwargs)

    return task_wrapper


# Register with all queues and store the task objects
for queue_name, broker_instance in brokers.items():
    task_func = _register_task_for_broker(queue_name, broker_instance)
    registered_tasks[queue_name] = task_func


def get_task_for_queue(queue: str):
    if queue not in registered_tasks:
        raise ValueError(f"Invalid queue '{queue}'. Available queues: {list(registered_tasks.keys())}")
    return registered_tasks[queue]

