from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.constants.enums.commodity_enums import (
    TenantCommodityGroupMappingSessionType,
    TenantCommodityGroupMappingSessionState,
    TenantCommodityGroupMappingSessionDataFormat,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class CommodityGroupMappingSessions(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodity_groups_mapping_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    commodity_group_id: Mapped[int] = mapped_column(nullable=False, index=True)
    session_type: Mapped[str] = mapped_column(nullable=False, index=True)
    state: Mapped[str] = mapped_column(nullable=True, index=True)
    data_format: Mapped[str] = mapped_column(nullable=False)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    def __repr__(self):
        return (
            f"<CommodityGroupMappingSessions id={self.id} commodity_group_id={self.cluster_id}"
            f" session_type={self.session_type}>"
        )

    @validates('session_type')
    def validate_session_type(self, key, value):
        allowed_types = TenantCommodityGroupMappingSessionType._value2member_map_
        if value not in allowed_types:
            raise AppValidationError(details={"session_type": "Invalid session type"})
        return value

    @validates('data_format')
    def validate_data_format(self, key, value):
        allowed_formats = TenantCommodityGroupMappingSessionDataFormat._value2member_map_
        if value not in allowed_formats:
            raise AppValidationError(details={"data_format": "Invalid data format"})
        return value

    @validates('state')
    def validate_state(self, key, value):
        allowed_states = TenantCommodityGroupMappingSessionState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value
