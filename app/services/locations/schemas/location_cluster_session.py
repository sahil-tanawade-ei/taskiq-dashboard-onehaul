from typing import Any

from app.constants.enums.location_enums import (
    ClusterMappingSessionDataFormat,
    ClusterMappingSessionState,
    ClusterMappingSessionType,
)
from app.extensions.base_schema import BaseSchema


class ClusterLocationSessionContent(BaseSchema):
    data: Any | None = None


class BaseClusterLocationSession(BaseSchema):
    cluster_id: int
    session_type: ClusterMappingSessionType
    data_format: ClusterMappingSessionDataFormat
    content: ClusterLocationSessionContent


class ClusterLocationSessionCreate(BaseClusterLocationSession):
    state: ClusterMappingSessionState = ClusterMappingSessionState.ACTIVE


class ClusterLocationSessionRead(BaseClusterLocationSession):
    id: int
    state: ClusterMappingSessionState


class ClusterLocationSessionUpdate(BaseSchema):
    session_type: ClusterMappingSessionType | None = None
    state: ClusterMappingSessionState | None = None
    data_format: ClusterMappingSessionDataFormat | None = None
    content: ClusterLocationSessionContent | None = None
