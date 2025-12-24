from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.schemas.get_charge_code_labels_schema import (
    GetChargeCodeConfigsResponse,
    GetChargeCodeConfigsRequest,
)


class GetChargeCodeLabels(AsyncBaseCommand):
    ENUM_MAPPINGS = {
        "applicable_units": "utility_app.constants.enums.charge_code_enums.ApplicableUnitTypes",
        "charge_categories": "utility_app.constants.enums.charge_code_enums.ChargeCategory",
        "applicability": "utility_app.constants.enums.charge_code_enums.ChargeCodeApplicability",
        "charge_types": "utility_app.constants.enums.charge_code_enums.ServiceChargeType",
        "service_types": "utility_app.constants.enums.global_enums.ServiceType",
    }

    def __init__(self, request_dto: GetChargeCodeConfigsRequest, db_session: AsyncSession):
        super().__init__(db_session, request_dto=request_dto)
        self.request_dto = request_dto

    async def execute(self) -> GetChargeCodeConfigsResponse:
        response = GetChargeCodeConfigsResponse()

        for field_name, enum_path in self.ENUM_MAPPINGS.items():
            if getattr(self.request_dto, field_name, False):
                labels = self._get_enum_labels(enum_path)
                setattr(response, field_name, {"labels": labels})

        if self.request_dto.charge_unit_calculations:
            labels = self.fetch_charge_unit_calculations()
            setattr(response, 'charge_unit_calculations', {"labels": labels})

        return response

    @staticmethod
    def _get_enum_labels(enum_path: str) -> list[dict[str, str]]:
        module_name, class_name = enum_path.rsplit(".", 1)
        module = __import__(module_name, fromlist=[class_name])
        enum_class = getattr(module, class_name)
        return [{ "key": member.value, "label": getattr(member, "label", format_label(member.name))} for member in enum_class]

    @staticmethod
    def fetch_charge_unit_calculations() -> dict[str, str]:
        from utility_app.constants.enums.charge_code_enums import APPLICABLE_UNIT_CALCULATION_MAP
        return APPLICABLE_UNIT_CALCULATION_MAP


def format_label(name: str) -> str:
    return " ".join(word.capitalize() for word in name.lower().split("_"))
