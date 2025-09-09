import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateFreeDaysType, SeaFclFreightRateTransportationMode, SeaFclFreightRateValidityBasis,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
)
from app.utils.csv_manager import CSVManager


# url = 'https://cdn.onehaul.dev/uploads/eba91f6569f430710a01d43e3e937d43/testing_rate_sheet.csv'

class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> list[dict[str, Any]]:
        rate_detail = await self.rate_detail_repo.find_by("id", self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        csv_data = CSVManager().csv_url_to_json(self.request_dto.csv_url)

        for row in csv_data:
            row["error"] = {}
            row["suggestions"] = {}
            row["is_valid"] = False

            self._validate_movement_type(row)
            self._validate_free_days(row, "origin_free_days")
            self._validate_free_days(row, "destination_free_days")
            self._validate_added_services(row)

            # origin location and transportation mode validations
            self._validate_origin_location1(row)
            self._validate_origin_location2(row)
            self._validate_origin_location3(row)
            self._validate_origin_transportation_mode1(row)
            self._validate_origin_transportation_mode2(row)

            # destination location and transportation mode validations
            self._validate_destination_location1(row)
            self._validate_destination_location2(row)
            self._validate_destination_location3(row)
            self._validate_destination_transportation_mode1(row)
            self._validate_destination_transportation_mode2(row)

            # validate master data existence
            self._validate_movement_via_location(row)
            self._validate_container(row)
            self._validate_commodity(row)
            self._validate_operator(row)
            self._validate_validities(row)
            self._validate_validity_basis(row)
            self._validate_services(row)

        return csv_data

    @staticmethod
    def _validate_movement_type(row: dict[str, Any]) -> None:
        possible_values = SeaFclFreightRateMovementType._value2member_map_
        movement_type = row.get("movement_type")

        if movement_type not in possible_values:
            row["error"]["movement_type"] = (
                f"Invalid movement type. Possible values are: {', '.join(possible_values)}"
            )

    @staticmethod
    def _validate_free_days(row: dict[str, Any], key: str) -> None:
        raw_value = row.get(key)

        if not raw_value:
            return

        try:
            free_days = json.loads(raw_value)
        except json.JSONDecodeError:
            row["error"][key] = {"_error": "Invalid JSON format"}
            return

        row["error"][key] = {}

        possible_types = SeaFclFreightRateFreeDaysType._value2member_map_

        free_days_type = free_days.get("type")

        if not free_days_type:
            row["error"][key]["type"] = (
                f"Free days type is required. Possible values are: {', '.join(possible_types)}"
            )
            return

        if free_days_type not in possible_types:
            row["error"][key]["type"] = (
                f"Invalid free days type. Possible values are: {', '.join(possible_types)}"
            )
            return

        if free_days_type == SeaFclFreightRateFreeDaysType.SPLIT.value:
            free_days.setdefault("detention_free_days", 0)
            free_days.setdefault("demurrage_free_days", 0)

        if free_days_type == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days.setdefault("total_free_days", 0)

        row[key] = json.dumps(free_days)

    def _validate_origin_location1(self, row: dict[str, Any]) -> None:
        if row.get("origin_location1") is None:
            row["error"]["origin_location1"] = "Origin location1 is required."
        else:
            location_data = self._get_location_value(row, "origin_location1")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["origin_location1"] = json.dumps(main_location)

            if not main_location:
                row["error"]["origin_location1"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["origin_location1"] = suggestions

    def _validate_origin_location2(self, row: dict[str, Any]) -> None:
        if row.get("origin_location2") is not None:
            location_data = self._get_location_value(row, "origin_location2")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["origin_location2"] = json.dumps(main_location)

            if not main_location:
                row["error"]["origin_location2"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["origin_location2"] = suggestions

    def _validate_origin_location3(self, row: dict[str, Any]) -> None:
        if row.get("origin_location3") is not None:
            location_data = self._get_location_value(row, "origin_location3")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["origin_location3"] = json.dumps(main_location)

            if not main_location:
                row["error"]["origin_location3"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["origin_location3"] = suggestions

    @staticmethod
    def _validate_origin_transportation_mode1(row: dict[str, Any]) -> None:
        if row.get("origin_location2") is not None:
            possible_values = SeaFclFreightRateTransportationMode._value2member_map_

            transportation_mode = row.get("origin_transportation_mode1")

            if transportation_mode not in possible_values:
                row["error"]["origin_transportation_mode1"] = (
                    f"Invalid transportation mode. Possible values are: {', '.join(possible_values)}"
                )
        else:
            row["origin_transportation_mode1"] = None

    @staticmethod
    def _validate_origin_transportation_mode2(row: dict[str, Any]) -> None:
        if row.get("origin_location3") is not None:
            possible_values = SeaFclFreightRateTransportationMode._value2member_map_

            transportation_mode = row.get("origin_transportation_mode2")

            if transportation_mode not in possible_values:
                row["error"]["origin_transportation_mode2"] = (
                    f"Invalid transportation mode. Possible values are: {', '.join(possible_values)}"
                )
        else:
            row["origin_transportation_mode2"] = None

    def _validate_destination_location1(self, row: dict[str, Any]) -> None:
        if row.get("destination_location1") is None:
            row["error"]["destination_location1"] = "Destination location1 is required."
        else:
            location_data = self._get_location_value(row, "destination_location1")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["destination_location1"] = json.dumps(main_location)

            if not main_location:
                row["error"]["destination_location1"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["destination_location1"] = suggestions

    def _validate_destination_location2(self, row: dict[str, Any]) -> None:
        if row.get("destination_location2") is not None:
            location_data = self._get_location_value(row, "destination_location2")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["destination_location2"] = json.dumps(main_location)

            if not main_location:
                row["error"]["destination_location2"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["destination_location2"] = suggestions

    def _validate_destination_location3(self, row: dict[str, Any]) -> None:
        if row.get("destination_location3") is not None:
            location_data = self._get_location_value(row, "destination_location3")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["destination_location3"] = json.dumps(main_location)

            if not main_location:
                row["error"]["destination_location3"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["destination_location3"] = suggestions

    @staticmethod
    def _validate_destination_transportation_mode1(row: dict[str, Any]) -> None:
        if row.get("destination_location2") is not None:
            possible_values = SeaFclFreightRateTransportationMode._value2member_map_

            transportation_mode = row.get("destination_transportation_mode1")

            if transportation_mode not in possible_values:
                row["error"]["destination_transportation_mode1"] = (
                    f"Invalid transportation mode. Possible values are: {', '.join(possible_values)}"
                )
        else:
            row["destination_transportation_mode1"] = None

    @staticmethod
    def _validate_destination_transportation_mode2(row: dict[str, Any]) -> None:
        if row.get("destination_location3") is not None:
            possible_values = SeaFclFreightRateTransportationMode._value2member_map_

            transportation_mode = row.get("destination_transportation_mode2")

            if transportation_mode not in possible_values:
                row["error"]["destination_transportation_mode2"] = (
                    f"Invalid transportation mode. Possible values are: {', '.join(possible_values)}"
                )
        else:
            row["destination_transportation_mode2"] = None

    @staticmethod
    def _validate_added_services(row: dict[str, Any]) -> None:
        row["error"]["added_services"] = ""

        if row.get("added_services") is None:
            row["error"]["added_services"] = "Added services is required."

        if row.get("added_services") is not None:
            try:
                added_services = json.loads(row.get("added_services"))
            except json.JSONDecodeError:
                row["error"]["added_services"] = {"_error": "Invalid JSON format"}
                return

            if not isinstance(added_services, list):
                row["error"]["added_services"] = {"_error": "Added services must be a list"}
                return

            for service in added_services:
                possible_values = ServiceType._value2member_map_

                if service not in possible_values:
                    row["error"]["added_services"] += f"Invalid service type '{service}',"

    @staticmethod
    def _validate_movement_via_location(row: dict[str, Any]) -> None:
        if row.get("movement_via_location") is not None:
            location_data = BulkValidateSeaFclFreightRates._get_location_value(row, "movement_via_location")
            main_location = location_data.get("main_location")
            suggestions = location_data.get("suggestions", [])

            row["movement_via_location"] = json.dumps(main_location)

            if not main_location:
                row["error"]["movement_via_location"] = "Invalid location."
                if suggestions:
                    row["suggestions"]["movement_via_location"] = suggestions
        else:
            row["movement_via_location"] = None

    @staticmethod
    def _get_location_value(row: dict[str, Any], key: str) -> dict[str, Any]:
        pass

    @staticmethod
    def _validate_container(row: dict[str, Any]) -> None:
        if row.get("container") is None:
            row["error"]["container"] = "Container is required."
        else:
            container = json.loads(row.get("container"))
            if container.get("id"):
                return
            else:
                # find container using name in db
                pass

    @staticmethod
    def _validate_commodity(row: dict[str, Any]) -> None:
        if row.get("commodity") is None:
            row["error"]["commodity"] = "Commodity is required."
        else:
            commodity = json.loads(row.get("commodity"))
            if commodity.get("id"):
                return
            else:
                # find commodity using name in db
                pass

    @staticmethod
    def _validate_operator(row: dict[str, Any]) -> None:
        if row.get("operator") is None:
            row["error"]["operator"] = "Operator is required."
        else:
            operator = json.loads(row.get("operator"))
            if operator.get("id"):
                return
            else:
                # find operator using name in db
                pass

    @staticmethod
    def _validate_validities(row: dict[str, Any]) -> None:
        if row.get("validity_start_date") is None:
            row["error"]["validity_start_date"] = "Validity start date is required."

        if row.get("validity_end_date") is None:
            row["error"]["validity_end_date"] = "Validity end date is required."

        if row.get("validity_start_date") and row.get("validity_end_date"):
            try:
                start_date = row.get("validity_start_date")
                end_date = row.get("validity_end_date")

                if start_date >= end_date:
                    row["error"]["validity_start_date"] = "Validity start date must be before validity end date."
            except Exception as e:
                row["error"]["validity_end_date"] = f"Error validating dates: {str(e)}"

    @staticmethod
    def _validate_validity_basis(row: dict[str, Any]) -> None:
        possible_values = SeaFclFreightRateValidityBasis._value2member_map_
        validity_basis = row.get("validity_basis")

        if validity_basis not in possible_values:
            row["error"]["validity_basis"] = (
                f"Invalid validity basis. Possible values are: {', '.join(possible_values)}"
            )

    @staticmethod
    def _validate_services(row: dict[str, Any]) -> None:
        if row.get("services") is None:
            row["error"]["services"] = "Services is required."
        else:
            try:
                services = json.loads(row.get("services"))
            except json.JSONDecodeError:
                row["error"]["services"] = {"_error": "Invalid JSON format"}
                return

            if not isinstance(services, list):
                row["error"]["services"] = {"_error": "Services must be a list"}
                return

            for service in services:
                if service.get("service_type") is None:
                    row["error"].setdefault("services", {})
                    row["error"]["services"].setdefault("_error", "")
                    row["error"]["services"]["_error"] += "Service type is required,"

                else:
                    pass

