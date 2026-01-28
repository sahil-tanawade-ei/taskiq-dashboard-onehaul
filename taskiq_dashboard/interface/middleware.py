import asyncio
import json
from datetime import datetime, timezone
from logging import getLogger
from typing import Any
from urllib.parse import urljoin

import httpx
from taskiq.abc.middleware import TaskiqMiddleware
from taskiq.compat import model_dump
from taskiq.message import TaskiqMessage
from taskiq.result import TaskiqResult

logger = getLogger('taskiq_dashboard.admin_middleware')

def _to_jsonable(value: Any) -> Any:
    """Helper to ensure return values don't crash the JSON serializer."""
    try:
        # Test if it's already serializable
        json.dumps(value)
        return value
    except (TypeError, ValueError):
        # If not, convert to string (handles models, datetimes, etc.)
        return str(value)

class DashboardMiddleware(TaskiqMiddleware):
    def __init__(
        self,
        url: str,
        api_token: str,
        timeout: float = 5.0,
        broker_name: str = 'default_broker',
        queue_name: str | None = None,
    ) -> None:
        super().__init__()
        self.url = url
        self.timeout = timeout
        self.api_token = api_token
        self.broker_name = broker_name
        self.queue_name = queue_name
        self._pending: set[asyncio.Task[Any]] = set()
        self._client: httpx.AsyncClient | None = None

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client

    async def startup(self) -> None:
        self._client = self._get_client()

    async def shutdown(self) -> None:
        if self._pending:
            await asyncio.gather(*self._pending, return_exceptions=True)
        if self._client is not None:
            await self._client.aclose()

    async def _spawn_request(self, endpoint: str, payload: dict[str, Any]) -> None:
        async def _send() -> None:
            client = self._get_client()
            try:
                resp = await client.post(
                    urljoin(self.url, endpoint),
                    headers={'access-token': self.api_token},
                    json=payload,
                )
                resp.raise_for_status()
            except Exception:
                logger.exception('Failed to report task status to dashboard at %s', endpoint)

        task = asyncio.create_task(_send())
        self._pending.add(task)
        task.add_done_callback(self._pending.discard)

    async def post_send(self, message: TaskiqMessage) -> None:
        dict_message: dict[str, Any] = model_dump(message)
        # Priority: explicit queue_name > labels > None
        q_name = self.queue_name or dict_message.get('labels', {}).get('queue')
        
        await self._spawn_request(
            f'api/tasks/{message.task_id}/queued',
            {
                'args': dict_message['args'],
                'kwargs': dict_message['kwargs'],
                'labels': dict_message['labels'],
                'queuedAt': self._now_iso(),
                'taskName': message.task_name,
                'worker': self.broker_name,
                'queue': q_name, # Standardized key
            },
        )

    async def pre_execute(self, message: TaskiqMessage) -> TaskiqMessage:
        dict_message: dict[str, Any] = model_dump(message)
        q_name = self.queue_name or dict_message.get('labels', {}).get('queue')
        
        await self._spawn_request(
            f'api/tasks/{message.task_id}/started',
            {
                'args': dict_message['args'],
                'kwargs': dict_message['kwargs'],
                'labels': dict_message['labels'],
                'startedAt': self._now_iso(),
                'taskName': message.task_name,
                'worker': self.broker_name,
                'queue': q_name,
            },
        )
        return message

    async def post_execute(self, message: TaskiqMessage, result: TaskiqResult[Any]) -> None:
        await self._spawn_request(
            f'api/tasks/{message.task_id}/executed',
            {
                'finishedAt': self._now_iso(),
                'executionTime': result.execution_time,
                'error': None if result.error is None else repr(result.error),
                'returnValue': {'return_value': _to_jsonable(result.return_value)},
            },
        )