import json
from typing import Any

from taskiq.compat import model_dump
from taskiq.message import TaskiqMessage
from taskiq.middlewares.taskiq_admin_middleware import TaskiqAdminMiddleware
from taskiq.result import TaskiqResult


def _to_jsonable(value: Any) -> Any:
    try:
        return json.loads(json.dumps(value, default=str))
    except (TypeError, ValueError):
        return str(value)


class SafeTaskiqAdminMiddleware(TaskiqAdminMiddleware):
    """Taskiq admin middleware with safe serialization and queue tracking."""

    def __init__(
        self,
        url: str,
        api_token: str,
        timeout: int = 5,
        taskiq_broker_name: str | None = None,
        queue_name: str | None = None,
    ) -> None:
        super().__init__(
            url=url,
            api_token=api_token,
            timeout=timeout,
            taskiq_broker_name=taskiq_broker_name,
        )
        self._queue_name = queue_name
        self._worker_name = taskiq_broker_name

    async def post_send(self, message: TaskiqMessage) -> None:
        dict_message: dict[str, Any] = model_dump(message)
        await self._spawn_request(
            f"/api/tasks/{message.task_id}/queued",
            {
                "args": dict_message["args"],
                "kwargs": dict_message["kwargs"],
                "labels": dict_message["labels"],
                "queuedAt": self._now_iso(),
                "taskName": message.task_name,
                "worker": self._worker_name,
                "queue": self._queue_name,
            },
        )

    async def pre_execute(self, message: TaskiqMessage) -> TaskiqMessage:
        dict_message: dict[str, Any] = model_dump(message)
        await self._spawn_request(
            f"/api/tasks/{message.task_id}/started",
            {
                "args": dict_message["args"],
                "kwargs": dict_message["kwargs"],
                "labels": dict_message["labels"],
                "startedAt": self._now_iso(),
                "taskName": message.task_name,
                "worker": self._worker_name,
                "queue": self._queue_name,
            },
        )
        return message

    async def post_execute(
        self,
        message: TaskiqMessage,
        result: TaskiqResult[Any],
    ) -> None:
        error = None if result.error is None else repr(result.error)
        payload = {
            "finishedAt": self._now_iso(),
            "executionTime": result.execution_time,
            "error": error,
            "returnValue": {"return_value": _to_jsonable(result.return_value)},
        }
        await self._spawn_request(
            f"/api/tasks/{message.task_id}/executed",
            payload,
        )
