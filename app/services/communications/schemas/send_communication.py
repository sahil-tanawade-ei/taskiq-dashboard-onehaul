from typing import Any

from app.extensions.base_schema import BaseSchema


class SendCommunicationRequest(BaseSchema):
    subscriber_id: str
    workflow_id: str
    payload: dict[str, Any] | None = None
    cc: list[str] | None = None
    bcc: list[str] | None = None


class SendCommunicationResponse(BaseSchema):
    status: str
    transaction_id: str | None = None