from app.extensions.base_schema import BaseSchema


class FiltersConfigRequest(BaseSchema):
    requirement_id: int

class FiltersConfigResponse(BaseSchema):
    pass