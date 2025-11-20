from contextvars import ContextVar
from typing import Dict, Optional, Any

request_context_headers: ContextVar[Optional[Dict[str, Any]]] = ContextVar(
    "request_context_headers",
    default=None
)


def store_context_headers(headers: Dict[str, Any]) -> None:
    request_context_headers.set(
        {k: str(v) for k, v in (headers or {}).items()}
    )


def add_context_headers(extra_headers: Dict[str, Any]) -> None:
    current_headers = request_context_headers.get() or {}
    updated = current_headers.copy()

    for key, value in (extra_headers or {}).items():
        updated[key] = str(value)

    request_context_headers.set(updated)


def get_context_headers() -> Dict[str, Any]:
    headers = request_context_headers.get()
    return headers.copy() if headers else {}


def clear_context_headers() -> None:
    request_context_headers.set(None)
