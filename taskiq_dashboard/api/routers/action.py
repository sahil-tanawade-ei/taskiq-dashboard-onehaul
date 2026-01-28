import typing as tp
import uuid
from logging import getLogger

import fastapi
from dishka.integrations import fastapi as dishka_fastapi
from fastapi.responses import RedirectResponse, Response
from starlette import status

from taskiq_dashboard.api.templates import jinja_templates
from taskiq_dashboard.domain.services.task_service import AbstractTaskRepository


if tp.TYPE_CHECKING:
    from taskiq import AsyncBroker, TaskiqScheduler
    from taskiq.scheduler.scheduled_task import ScheduledTask


router = fastapi.APIRouter(
    prefix='/actions',
    tags=['Action'],
    route_class=dishka_fastapi.DishkaRoute,
)
logger = getLogger(__name__)


@router.post(
    '/run/{task_name}',
    name='Kick task',
)
async def handle_task_run(
    request: fastapi.Request,
    task_name: str,
) -> Response:
    broker: AsyncBroker | None = request.app.state.broker
    if broker is None:
        logger.error('No broker configured to handle task kick', extra={'task_name': task_name})
        return Response(status_code=status.HTTP_400_BAD_REQUEST, content=b'No broker configured')

    # Search all brokers if CombinedBroker (has 'brokers' attribute)
    # This is needed because tasks can be registered on different brokers (default, critical, high, low)
    task = None
    if hasattr(broker, 'brokers') and isinstance(broker.brokers, dict):
        # Search through all brokers to find the task
        for b in broker.brokers.values():
            task = b.find_task(task_name)
            if task:
                break
    else:
        # Single broker - use normal find_task
        task = broker.find_task(task_name)
    
    if not task:
        logger.error('Task not found in broker', extra={'task_name': task_name})
        return Response(status_code=status.HTTP_404_NOT_FOUND, content=b'Task not found')

    await task.kicker().with_task_id(str(uuid.uuid4())).kiq()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    '/rerun/{task_id}',
    name='Retry task',
)
async def handle_task_rerun(
    request: fastapi.Request,
    task_id: uuid.UUID,
    repository: dishka_fastapi.FromDishka[AbstractTaskRepository],
) -> Response:
    broker: AsyncBroker | None = request.app.state.broker
    if broker is None:
        logger.error('No broker configured to handle task kick', extra={'task_id': task_id})
        return Response(status_code=status.HTTP_400_BAD_REQUEST, content=b'No broker configured')

    existing_task = await repository.get_task_by_id(task_id)
    if existing_task is None:
        logger.error('Task not found in repository', extra={'task_id': str(task_id)})
        return Response(status_code=status.HTTP_404_NOT_FOUND, content=b'Task not found')
    
    # Search all brokers if CombinedBroker (has 'brokers' attribute)
    # This is needed because tasks can be registered on different brokers (default, critical, high, low)
    task = None
    if hasattr(broker, 'brokers') and isinstance(broker.brokers, dict):
        # Search through all brokers to find the task
        for b in broker.brokers.values():
            task = b.find_task(existing_task.name)
            if task:
                break
    else:
        # Single broker - use normal find_task
        task = broker.find_task(existing_task.name)
    
    if not task:
        logger.error('Task not found in broker', extra={'task_name': existing_task.name})
        return Response(status_code=status.HTTP_404_NOT_FOUND, content=b'Task not found')
    new_task_id = str(uuid.uuid4())
    await (
        task.kicker()
        .with_task_id(new_task_id)
        .with_labels(**existing_task.labels)
        .kiq(
            *existing_task.args,
            **existing_task.kwargs,
        )
    )

    return jinja_templates.TemplateResponse(
        'partial/notification.html',
        {
            'request': request,
            'message': (
                f"""
                Task retry started with ID
                <a class="underline hover:ctp-text-lavander" href="/tasks/{new_task_id}">
                    {new_task_id}.
                </a>
                """
            ),
        },
        status_code=status.HTTP_200_OK,
    )


@router.get(
    '/delete/{task_id}',
    name='Delete task',
)
async def handle_task_delete(
    task_id: uuid.UUID,
    repository: dishka_fastapi.FromDishka[AbstractTaskRepository],
) -> Response:
    await repository.delete_task(task_id)
    return RedirectResponse(
        url='/',
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )


@router.post(
    '/schedule/run/{schedule_id}',
    name='Run schedule',
)
async def handle_schedule_run(
    request: fastapi.Request,
    schedule_id: str,
) -> Response:
    """Run a scheduled task immediately."""
    broker: AsyncBroker | None = request.app.state.broker
    scheduler: TaskiqScheduler | None = request.app.state.scheduler
    
    if broker is None:
        logger.error('No broker configured', extra={'schedule_id': schedule_id})
        return Response(status_code=status.HTTP_400_BAD_REQUEST, content=b'No broker configured')
    
    # Find the schedule
    schedule_obj = None
    schedule_source = None
    
    # Check active schedules
    if scheduler:
        for source in scheduler.sources:
            for schedule in await source.get_schedules():
                if schedule.schedule_id == schedule_id:
                    schedule_obj = schedule
                    schedule_source = source
                    break
            if schedule_obj:
                break
    
    if not schedule_obj:
        logger.error('Schedule not found', extra={'schedule_id': schedule_id})
        return Response(status_code=status.HTTP_404_NOT_FOUND, content=b'Schedule not found')
    
    # Find the task in broker
    task = None
    if hasattr(broker, 'brokers') and isinstance(broker.brokers, dict):
        for b in broker.brokers.values():
            task = b.find_task(schedule_obj.task_name)
            if task:
                break
    else:
        task = broker.find_task(schedule_obj.task_name)
    
    if not task:
        logger.error('Task not found in broker', extra={'task_name': schedule_obj.task_name})
        return Response(status_code=status.HTTP_404_NOT_FOUND, content=b'Task not found')
    
    # Run the task with schedule's args and kwargs
    new_task_id = str(uuid.uuid4())
    await (
        task.kicker()
        .with_task_id(new_task_id)
        .with_labels(**schedule_obj.labels)
        .kiq(
            *schedule_obj.args,
            **schedule_obj.kwargs,
        )
    )
    
    return jinja_templates.TemplateResponse(
        'partial/notification.html',
        {
            'request': request,
            'message': (
                f"""
                Schedule task run started with ID
                <a class="underline hover:ctp-text-lavander" href="/tasks/{new_task_id}">
                    {new_task_id}.
                </a>
                """
            ),
        },
        status_code=status.HTTP_200_OK,
    )
