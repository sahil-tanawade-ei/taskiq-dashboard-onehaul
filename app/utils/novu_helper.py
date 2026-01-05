from typing import Any

import httpx
from novu_py import (
    CreateSubscriberRequestDto,
    Novu,
    TriggerEventRequestDto,
    UpdateSubscriberChannelRequestDto,
)
from pydantic import UUID4

from app.core.config import settings


async def trigger(
        workflow_id: str, subscriber_id: str, payload: dict[str, Any], overrides: dict[str, Any] | None = None
) -> dict[str, Any]:
    """
    Trigger a workflow in Novu asynchronously and return with status and transaction_id.
    """
    async with Novu(
            secret_key=settings.novu.NOVU_SECRET_KEY,
            async_client=httpx.AsyncClient()
    ) as novu:
        response = novu.trigger(
            trigger_event_request_dto=TriggerEventRequestDto(
                workflow_id=workflow_id,
                to=subscriber_id,
                payload=payload,
                overrides=overrides
            )
        )
        # Defensive: handle missing result or fields
        result = getattr(response, 'result', None)
        status = str(getattr(result, 'status', None)) if result and getattr(result, 'status', None) else None
        transaction_id = getattr(result, 'transaction_id', None) if result else None
        return {
            'status': status,
            'transaction_id': transaction_id
        }


async def create_subscriber(subscriber_info: dict[str, Any]) -> dict[str, Any]:
    """
    Create a subscriber in Novu asynchronously.
    Accepts a dictionary with subscriber fields (subscriber_id, email, first_name, last_name, phone, avatar, etc).
    """
    async with Novu(
            secret_key=settings.novu.NOVU_SECRET_KEY,
            async_client=httpx.AsyncClient()
    ) as novu:
        payload = CreateSubscriberRequestDto(**subscriber_info)

        response = novu.subscribers.create(create_subscriber_request_dto=payload)

        return getattr(response, "result", None)


async def update_subscriber_credentials(subscriber_id: str, subscriber_credentials_info: dict[str, Any]) -> dict[
    str, Any]:
    """
    Create a subscriber in Novu asynchronously.
    Accepts a dictionary with subscriber fields (subscriber_id, email, first_name, last_name, phone, avatar, etc).
    """
    async with Novu(
            secret_key=settings.novu.NOVU_SECRET_KEY,
            async_client=httpx.AsyncClient()
    ) as novu:
        payload = UpdateSubscriberChannelRequestDto(**subscriber_credentials_info)

        response = novu.subscribers.credentials.update(subscriber_id=subscriber_id,
                                                       update_subscriber_channel_request_dto=payload)

        return getattr(response, "result", None)


def get_novu_subscriber_id(oh_tenant_id: int, user_reference_id: UUID4) -> str:
    return f"{oh_tenant_id}:{user_reference_id}"
