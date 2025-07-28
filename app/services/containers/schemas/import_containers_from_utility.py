from app.extensions.base_schema import BaseSchema


class ImportContainersFromUtilityRequest(BaseSchema):
    pass


class ImportContainersFromUtilityResponse(BaseSchema):
    success: bool
    message: str
    imported_containers_count: int
