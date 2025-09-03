import inspect
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


class BaseHooks:
    def __init__(self, model: Any, db_session: AsyncSession):
        self.model = model
        self.db_session = db_session

    async def run_hooks(
            self, hook_type: str, *args: Any, raise_on_error: bool = True, **kwargs: Any
    ):
        methods = [
            member
            for _, member in inspect.getmembers(self, predicate=inspect.ismethod)
            if getattr(getattr(member, "__func__", None), "_hook_type", None) == hook_type
        ]

        methods.sort(key=lambda m: m.__name__)

        errors = []

        for method in methods:
            try:
                result = method(*args, **kwargs)
                if inspect.isawaitable(result):
                    await result
            except Exception as exc:
                if raise_on_error:
                    raise
                errors.append(exc)

        return errors if not raise_on_error else None
