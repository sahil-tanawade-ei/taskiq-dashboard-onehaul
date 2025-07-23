from typing import Dict, Any

from app.extensions.base_schema import BaseSchema


class SendCommunicationRequest(BaseSchema):
    subscriber_id: str
    workflow_id: str
    payload: Dict[str, Any] | None = None


class SendCommunicationResponse(BaseSchema):
    status: str
    transaction_id: str | None = None