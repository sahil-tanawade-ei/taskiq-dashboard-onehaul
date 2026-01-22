from datetime import datetime, timedelta
import inspect
from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from taskiq_redis import RedisScheduleSource

from app.core.config import settings
from app.core.request_context import get_context_headers
from app.db.primary_db.engine import get_primary_db_session
from app.db.transaction import transaction


class BaseCommand:
    async def validate_request(self):
        pass

    async def execute(self):
        await self.validate_request()


class AsyncBaseCommand(ABC):
    def __init__(self, db_session: AsyncSession, with_transaction: bool = True, request_dto=None):
        self.db_session = db_session
        self.with_transaction = with_transaction
        self.request_dto = request_dto

    async def run(self):
        if self.with_transaction:
            async with transaction(self.db_session):
                return await self.execute()
        return await self.execute()

    @abstractmethod
    async def execute(self):
        ...

    @classmethod
    def get_task_name(cls) -> str:
        return f"{cls.__name__}.run_task"

    @classmethod
    def get_request_dto_type(cls):
        sig = inspect.signature(cls.__init__)
        param = sig.parameters.get("request_dto")
        if not param:
            return None

        if not param or param.annotation is inspect._empty:
            raise AttributeError(
                f"{cls.__name__}.__init__ must define a type annotation for 'request_dto'"
            )
        return param.annotation

    @classmethod
    def as_task(cls, queue: str = "default"):
        from celery_worker import celery_app, run_async

        task_name = cls.get_task_name()

        @celery_app.task(name=task_name, queue=queue)
        def _task(data: dict):

            async def _run():
                data_local = data or {}
                from app.core.request_context import clear_context_headers, store_context_headers

                headers = {}
                if data_local.get("x_tenant") is not None:
                    headers["x-tenant"] = data_local.get("x_tenant")
                    headers['x-tenant-oh-id'] = data_local.get('x-tenant-oh-id')
                    headers['tenant_id'] = data_local.get('tenant_id')
                    headers['tenant_entity_id'] = data_local.get('tenant_entity_id')

                if isinstance(data_local.get("headers"), dict):
                    for k, v in data_local.get("headers").items():
                        headers[k] = str(v)

                try:
                    if headers:
                        store_context_headers(headers)

                    async with get_primary_db_session(x_tenant=data_local.get('x_tenant')) as session:
                        request_dto_type = cls.get_request_dto_type()
                        if not request_dto_type:
                            command = cls(db_session=session)
                        else:
                            request_dto = request_dto_type.model_validate(data_local)
                            command = cls(db_session=session, request_dto=request_dto)
                        result = await command.run()

                        return result.to_dict() if hasattr(result, "to_dict") else result
                finally:
                    clear_context_headers()

            return run_async(_run())

        return _task

    @classmethod
    def delay(cls, request_data: dict) -> Any:
        from celery_worker import celery_app

        context_headers = get_context_headers()

        request_data['x_tenant'] = context_headers.get('x-tenant')
        request_data['x-tenant-oh-id'] = context_headers.get('x-tenant-oh-id')
        request_data['tenant_id'] = context_headers.get('tenant_id')
        request_data['tenant_entity_id'] = context_headers.get('tenant_entity_id')

        task = celery_app.tasks.get(cls.get_task_name())
        if not task:
            raise RuntimeError(
                f"Task {cls.get_task_name()} is not registered. "
                f"Did you forget to call {cls.__name__}.as_task() at startup?"
            )
        return task.delay(request_data)

    @classmethod
    async def kiq(
            cls,
            queue: str = "default",
            task_name: str = None,
            request_data: dict[str, Any] = None,
            delay: int | None = None,
    ) -> None:
        data = request_data or {}
        context_headers = get_context_headers()

        data['_context'] = {
            'x-tenant': context_headers.get('x-tenant'),
            'x-tenant-oh-id': context_headers.get('x-tenant-oh-id'),
            'tenant_id': context_headers.get('tenant_id'),
            'tenant_entity_id': context_headers.get('tenant_entity_id'),
            'all_headers': context_headers
        }
        from app.core.taskiq import get_task_for_queue

        # Get the task function registered on the broker for the specified queue
        task_func = get_task_for_queue(queue)

        if delay is not None:
            redis_source = RedisScheduleSource(url=str(settings.redis.REDIS_URL))
            run_at = datetime.now() + timedelta(seconds=delay)
            await task_func.schedule_by_time(
                redis_source,
                delay,
                cls.__module__,
                cls.__name__,
                data,
            )
        else:
            await task_func.kiq(
                cls.__module__,
                cls.__name__,
                data
            )
