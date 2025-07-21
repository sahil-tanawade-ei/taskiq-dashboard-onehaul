from typing import Dict, Any, Optional

from pydantic import Field

from app.extensions.base_schema import BaseSchema


class SendCommunicationRequest(BaseSchema):
    subscriber_id: str = Field(..., description="The ID of the subscriber to send the communication to.")
    workflow_id: str = Field(..., description="The ID of the workflow to trigger.")
    payload: Dict[str, Any] = Field({}, description="The payload to send with the communication.")


class SendCommunicationResponse(BaseSchema):
    status: str = Field(..., description="The status of the communication.")
    transaction_id: Optional[str] = Field(None, description="The transaction ID of the communication.") 