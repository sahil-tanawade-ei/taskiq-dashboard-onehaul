from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from functools import wraps
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


@asynccontextmanager
async def transaction(session: AsyncSession):
    if session.in_transaction():
        async with session.begin_nested():
            yield
    else:
        async with session.begin():
            yield


def transactional(session: AsyncSession):
    def decorator(func: Callable[..., Awaitable[Any]]):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            if session.in_transaction():
                async with session.begin_nested():
                    return await func(*args, **kwargs)
            else:
                async with session.begin():
                    return await func(*args, **kwargs)

        return wrapper

    return decorator
