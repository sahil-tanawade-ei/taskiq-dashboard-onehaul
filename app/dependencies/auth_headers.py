from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.constants.enums.global_enums import Platform

security = HTTPBearer()


async def auth_dependency(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        x_platform: str = Header(..., description="Platform identifier (e.g., 'app', 'admin' or 'tenant')")
):
    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid authentication scheme"
        )

    if x_platform not in [platform.value for platform in Platform]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid platform: {x_platform}. Must be one of {[platform.value for platform in Platform]}"
        )

    return
