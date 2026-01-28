import json
import typing as tp
import uuid
from urllib.parse import urlencode

import fastapi
import pydantic
from dishka.integrations import fastapi as dishka_fastapi
from fastapi.responses import HTMLResponse

from taskiq_dashboard.api.templates import jinja_templates
from taskiq_dashboard.domain.dto.task_status import TaskStatus
from taskiq_dashboard.domain.services.task_service import AbstractTaskRepository


router = fastapi.APIRouter(
    prefix='',
    tags=['Tasks'],
    route_class=dishka_fastapi.DishkaRoute,
)


class TaskFilter(pydantic.BaseModel):
    q: str = ''
    status: TaskStatus | None = None
    queue: str | None = None
    limit: int = 20
    offset: int = 0
    sort_by: tp.Literal['started_at', 'finished_at'] = 'started_at'
    sort_order: tp.Literal['asc', 'desc'] = 'desc'

    @pydantic.field_validator('status', mode='before')
    @classmethod
    def validate_status(
        cls,
        value: TaskStatus | str | int | None,
    ) -> TaskStatus | None:
        if value is None or (isinstance(value, str) and value in ('null', 'None', '')):
            return None
        if isinstance(value, str) and value.isdigit():
            try:
                return TaskStatus(int(value))
            except ValueError:
                return None
        if isinstance(value, int):
            try:
                return TaskStatus(value)
            except ValueError:
                return None
        return value  # type: ignore[return-value]

    @pydantic.field_validator('queue', mode='before')
    @classmethod
    def validate_queue(
        cls,
        value: str | None,
    ) -> str | None:
        if value in (None, '', 'null', 'None'):
            return None
        return value

    @pydantic.field_serializer('status', mode='plain')
    def serialize_status(
        self,
        value: TaskStatus | None,
    ) -> str | None:
        if value is None:
            return 'null'
        return str(value.value)

    model_config = pydantic.ConfigDict(
        extra='ignore',
    )


@router.get(
    '/',
    name='Task list view',
    response_class=HTMLResponse,
)
async def search_tasks(
    request: fastapi.Request,
    repository: dishka_fastapi.FromDishka[AbstractTaskRepository],
    query: tp.Annotated[TaskFilter, fastapi.Query(...)],
    hx_request: tp.Annotated[bool, fastapi.Header(description='Request from htmx')] = False,  # noqa: FBT002
) -> HTMLResponse:
    page_limit = 20
    total_count = await repository.count_tasks(
        name=query.q,
        status=query.status,
        queue=query.queue,
    )
    tasks = await repository.find_tasks(
        name=query.q,
        status=query.status,
        queue=query.queue,
        limit=page_limit,
        offset=query.offset,
        sort_by=query.sort_by,
        sort_order=query.sort_order,
    )
    queues = await repository.list_queues()

    from app.tkq import QUEUES as TASKIQ_QUEUES
    configured_queues = [name for name, _ in TASKIQ_QUEUES]
    queues = sorted({*queues, *configured_queues})

    # Ensure offset doesn't exceed total_count
    if query.offset >= total_count and total_count > 0:
        query.offset = 0
    current_page = (query.offset // page_limit) + 1
    total_pages = max((total_count + page_limit - 1) // page_limit, 1) if total_count > 0 else 0
    headers: dict[str, str] = {}
    template_name = 'home.html'
    if hx_request:
        headers = {
            'HX-Push-Url': '/?' + urlencode(query.model_dump(exclude={'limit', 'offset'})),
        }
        template_name = 'partial/task_list_section.html'
    return jinja_templates.TemplateResponse(
        template_name,
        {
            'request': request,
            'results': [task.model_dump() for task in tasks],
            'total_count': total_count,
            'current_page': current_page,
            'total_pages': total_pages,
            'limit': page_limit,
            'queues': queues,
            **query.model_dump(),
        },
        headers=headers,
    )


@router.get(
    '/tasks/{task_id:uuid}',
    name='Task details view',
    response_class=HTMLResponse,
)
async def task_details(
    request: fastapi.Request,
    repository: dishka_fastapi.FromDishka[AbstractTaskRepository],
    task_id: uuid.UUID,
) -> HTMLResponse:
    """
    Display detailed information for a specific task.
    """
    task = await repository.get_task_by_id(task_id)
    if task is None:
        return jinja_templates.TemplateResponse(
            name='404.html',
            context={
                'request': request,
                'message': f'Task with ID {task_id} not found',
            },
            status_code=404,
        )
    result_json = None
    if task.result:
        result_json = json.dumps(task.result, indent=2, ensure_ascii=False)
    return jinja_templates.TemplateResponse(
        name='task_details.html',
        context={
            'request': request,
            'task': task,
            'task_result': result_json,
            'enable_actions': request.app.state.broker is not None,
            'enable_additional_actions': False,  # Placeholder for future features like retries with different args
        },
    )
