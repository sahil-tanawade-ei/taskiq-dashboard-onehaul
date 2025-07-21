from typing import Dict, Any
from app.core.config import settings
from novu_py import Novu, TriggerEventRequestDto, CreateSubscriberRequestDto
import httpx


async def trigger(workflow_id: str, subscriber_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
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
                payload=payload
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

async def create_subscriber(subscriber_info: Dict[str, Any]) -> Dict[str, Any]:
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
        if hasattr(response, "to_dict"):
            return response.to_dict()
        elif hasattr(response, "__dict__"):
            return dict(response.__dict__)
        else:
            return {"result": response}
