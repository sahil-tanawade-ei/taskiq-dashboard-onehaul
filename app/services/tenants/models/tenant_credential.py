from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import validates

from app.extensions.base_model_mixin import BaseModelMixin
from app.services.tenants.tenant_constants import (
    TENANT_CREDENTIAL_ACTIVE_STATE,
    TENANT_CREDENTIAL_VALID_STATES,
    VALID_TENANT_CREDENTIAL_TYPES,
)


class TenantCredential(BaseModelMixin):
    __tablename__ = 'tenant_credentials'

    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, index=True)
    credential_type = Column(String(50), nullable=False, index=True)
    credential_data = Column(JSONB, default={}, nullable=False)
    state = Column(String(50), default=TENANT_CREDENTIAL_ACTIVE_STATE, nullable=False, index=True)

    def __repr__(self):
        return (f"<TenantCredential(id={self.id}, tenant_id={self.tenant_id}, "
                f"credential_type='{self.credential_type}', state='{self.state}')>")

    @validates('state')
    def validate_state(self, _, value):
        if value not in TENANT_CREDENTIAL_VALID_STATES:
            raise ValueError(f"Invalid state: {self.state}. Valid states are: {TENANT_CREDENTIAL_VALID_STATES}")
        return value

    @validates('credential_type')
    def validate_credential_type(self, _, value):
        if value not in VALID_TENANT_CREDENTIAL_TYPES:
            raise ValueError(f"Invalid credential type: {self.credential_type}.")
        return value
