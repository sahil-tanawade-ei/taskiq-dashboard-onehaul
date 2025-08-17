import inspect
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


class BaseHooks:
    def __init__(self, model: Any, db_session: AsyncSession):
        self.model = model
        self.session = db_session

    async def run_hooks(
            self, decorator_type: str, *args: Any, raise_on_error: bool = True,
            **kwargs: Any
    ):
        methods = []

        for _, member in inspect.getmembers(self, predicate=inspect.ismethod):
            fn = getattr(member, "__func__", None)  # underlying function
            if fn is None:
                continue
            if getattr(fn, "_hook_type", None) == decorator_type:
                order = getattr(fn, "_hook_order", 0)
                methods.append((order, member))

        methods.sort(key=lambda t: (t[0], t[1].__name__))

        errors = []
        for _, method in methods:
            try:
                result = method(*args, **kwargs)
                if inspect.isawaitable(result):
                    await result
            except Exception as exc:
                if raise_on_error:
                    raise
                errors.append(exc)

        if not raise_on_error:
            return errors
        return None
