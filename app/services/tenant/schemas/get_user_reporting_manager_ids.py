from app.extensions.base_schema import BaseSchema


class GetUserReportingManagerIdsRequest(BaseSchema):
    user_id: int
    functional_mapping_id: int


class GetUserReportingManagerIdsResponse(BaseSchema):
    reporting_manager_ids: list[int]

