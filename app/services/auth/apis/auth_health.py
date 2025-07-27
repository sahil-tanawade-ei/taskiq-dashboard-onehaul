from app.services.auth.auth_api_router import AuthApiRouter

router = AuthApiRouter()


@router.post("/auth_health", response_model=dict)
async def auth_health():
    return {"message": "This endpoint is not implemented yet."}
