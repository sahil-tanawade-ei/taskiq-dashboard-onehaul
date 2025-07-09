from fastapi import APIRouter, Depends

from app.dependencies.auth_handler import AuthHandler


class BaseApiRouter(APIRouter):
    def __init__(self, *args, **kwargs):
        dependencies = kwargs.pop("dependencies", [])
        dependencies.append(Depends(AuthHandler()))
        super().__init__(*args, dependencies=dependencies, **kwargs)
