from contextvars import ContextVar
from typing import Dict, Optional

request_context_headers: ContextVar[Optional[Dict[str, str]]] = ContextVar(
    "request_context_headers",
    default=None
)


def store_context_headers(headers: Dict[str, str]) -> None:
    request_context_headers.set(
        {k: str(v) for k, v in (headers or {}).items()}
    )


def add_context_headers(extra_headers: Dict[str, str]) -> None:
    current_headers = request_context_headers.get() or {}
    updated = current_headers.copy()

    for key, value in (extra_headers or {}).items():
        updated[key] = str(value)

    request_context_headers.set(updated)


def get_context_headers() -> Dict[str, str]:
    headers = request_context_headers.get()
    return headers.copy() if headers else {}
