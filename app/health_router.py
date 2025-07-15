from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse

from app.core.redis_cache import redis_cache
from app.db.primary_db.engine import get_primary_db

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/", summary="Basic health check")
async def health_check():
    return JSONResponse(content={"status": "ok"})


@router.get("/redis", summary="Redis health check")
async def redis_health_check():
    await redis_cache.set("health_check", "ok", expire=50)

    value = await redis_cache.get("health_check")
    if value.decode("utf-8") == "ok":
        return JSONResponse(content={"status": "ok"})
    else:
        return JSONResponse(
            content={"status": "error", "message": "Redis health check failed"},
            status_code=500
        )


@router.get("/database", summary="Database health check")
async def database_health_check(db_session: AsyncSession = Depends(get_primary_db)):
    try:
        await db_session.execute(text("SELECT 1"))
        return JSONResponse(content={"status": "ok"})
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )
