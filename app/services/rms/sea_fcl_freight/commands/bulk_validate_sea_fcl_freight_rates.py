import json
from enum import Enum
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.commands.search_typesense_locations import (
    SearchTypesenseLocations,
)
from utility_app.services.locations.schemas.search_typesense_locations import (
    SearchTypeSenseLocationsRequest,
)

from app.constants.enums.rms_enums import (
    RateDetailSessionSessionType,
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis, RateDetailSessionState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager


# url = "https://cdn.onehaul.dev/uploads/76ca4b8ef8f55564691cdc4302ed6ccb/raw_rates.csv"
class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self.rate_detail_repo.find_by("id", self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        csv_data = CSVManager().csv_url_to_json(self.request_dto.csv_url)

        for row in csv_data:
            row["error"] = {}
            row["is_valid"] = True

            row = self._remove_empty_fields(row)

            self._validate_movement_type(row)
            self._validate_free_days(row, "origin_free_days")
            self._validate_free_days(row, "destination_free_days")
            self._validate_added_services(row)

            await self._validate_location_group(row, prefix="origin")
            await self._validate_location_group(row, prefix="destination")

            await self._validate_movement_via_location(row)

            await self._validate_container(row)
            await self._validate_commodity(row)
            await self._validate_operator(row)

            self._validate_validities(row)
            self._validate_validity_basis(row)
            self._validate_services(row)

            if row["error"]:
                row["error"] = json.dumps(row["error"])
                row["is_valid"] = False

        response_dict = {
            "rate_detail_id": rate_detail.id,
            "csv_url": CSVManager().json_to_csv_url(
                csv_data,
                f"bulk-sea-fcl-freight-rates-validated-{rate_detail.id}.csv"
            ),
        }

        await self._create_rate_detail_session(rate_detail.id, response_dict['csv_url'])

        return BulkValidateSeaFclFreightRatesResponse.model_validate(response_dict)

    async def _create_rate_detail_session(self, rate_detail_id: int, csv_url: str) -> None:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": rate_detail_id,
                "session_type": RateDetailSessionSessionType.VALIDATION.value,
                "data_format": "csv",
                "content": {"data": {"url": csv_url}},
                "state": RateDetailSessionState.ACTIVE,
            }
        )
        """
        https://cdn.onehaul.dev/uploads/2363d36aba293dad1e1373b4876639d0/bulk-sea-fcl-freight-rates-validated-194.csv
        """

        await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()

    @staticmethod
    def _remove_empty_fields(row: dict) -> dict:
        for k, v in row.items():
            if v in ["", "null", "[]", "{}"]:
                row[k] = None

        return row

    @staticmethod
    def _add_error(row: dict[str, Any], field: str, message: str, suggestions: list | None = None) -> None:
        row["error"].setdefault(field, {})
        row["error"][field]["message"] = message
        if suggestions:
            row["error"][field]["suggestions"] = suggestions

        row["is_valid"] = False

    def _validate_enum(self, row: dict[str, Any], field: str, enum_cls: type[Enum]) -> None:
        value = row.get(field).lower() if row.get(field) else None
        possible_values = [str(e.value) for e in enum_cls]

        if value not in possible_values:
            self._add_error(
                row, field,
                f"Invalid {field}",
                list(possible_values)
            )

    def _parse_json_field(self, row: dict[str, Any], key: str, expected_type: type) -> Any | None:
        raw_value = row.get(key)
        if raw_value is None:
            return None
        try:
            parsed = json.loads(raw_value)
            if not isinstance(parsed, expected_type):
                raise AppValidationError(f"{key} must be {expected_type.__name__}")
            return parsed
        except (json.JSONDecodeError, ValueError) as e:
            self._add_error(row, key, str(e))
            return None

    def _validate_movement_type(self, row: dict[str, Any]) -> None:
        movement_type = row.get("movement_type")

        possible_values = SeaFclFreightRateMovementType._value2member_map_

        for value in possible_values:
            if movement_type in value:
                row["movement_type"] = value
                break

        if row.get("movement_type") not in possible_values:
            self._add_error(
                row=row, field="movement_type",
                message=f"Invalid movement type: {movement_type}",
                suggestions=list(possible_values)
            )

    def _validate_free_days(self, row: dict[str, Any], key: str) -> None:
        free_days = self._parse_json_field(row, key, dict)

        if not free_days:
            return

        possible_types = SeaFclFreightRateFreeDaysType._value2member_map_
        fd_type = free_days.get("type")

        if not fd_type or fd_type not in possible_types:
            self._add_error(
                row, key, "Invalid free days type", list(possible_types)
            )
            return

        if fd_type == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days.setdefault("detention_free_days", 0)
            free_days.setdefault("demurrage_free_days", 0)

        if fd_type == SeaFclFreightRateFreeDaysType.SPLIT.value:
            free_days.setdefault("total_free_days", 0)

        row[key] = json.dumps(free_days)

    def _validate_added_services(self, row: dict[str, Any]) -> None:
        added_services = self._parse_json_field(row, "added_services", list)

        if added_services is None:
            self._add_error(row, "added_services", "Added services is required.")
            return

        possible_values = ServiceType._value2member_map_
        invalid_services = [s for s in added_services if s.lower() not in possible_values]

        if invalid_services:
            self._add_error(
                row,
                "added_services",
                f"Invalid service(s): {', '.join(invalid_services)}. "
                f"Possible values: {', '.join(possible_values)}"
            )

    async def _validate_location_group(self, row: dict[str, Any], prefix: str) -> None:
        for index, facility_types in {
            1: [LocationFacilityType.SEAPORT.value, LocationFacilityType.DEPOT.value, LocationFacilityType.ICD.value],
            2: [LocationFacilityType.SEAPORT.value, LocationFacilityType.ICD.value],
            3: [LocationFacilityType.SEAPORT.value],
        }.items():
            key = f"{prefix}_location{index}"

            if row.get(key) is None and index == 1:
                self._add_error(row, key, f"{prefix.capitalize()} location{index} is required.")
                continue

            if row.get(key):
                filters = {
                    "search_query": row.get(key),
                    "type": LocationType.FACILITY.value,
                    "facility_type": facility_types,
                }
                location_data = await self._get_location_value(row, key, filters)

                main_location = location_data.get("main_location")
                row[key] = json.dumps(main_location)
                if not main_location:
                    self._add_error(row, key, "Invalid location.", location_data.get("suggestions"))

            tm_key = f"{prefix}_transportation_mode{index - 1}"

            if index > 1:
                self._validate_enum(row, tm_key, SeaFclFreightRateTransportationMode)

    async def _validate_movement_via_location(self, row: dict[str, Any]) -> None:
        key = "movement_via_location"

        if not row.get(key):
            row[key] = None
            return

        location_json = self._parse_json_field(row, key, dict)

        filters = {
            "search_query": location_json.get("name"),
            "type": LocationType.FACILITY.value,
            "facility_type": [LocationFacilityType.SEAPORT.value],
        }

        location_data = await self._get_location_value(row, key, filters)
        main_location = location_data.get("main_location")
        row[key] = json.dumps(main_location)

        if not main_location:
            self._add_error(row, key, "Invalid location.", location_data.get("suggestions"))

    @staticmethod
    async def _get_location_value(_row: dict[str, Any], _key: str, filters: dict[str, Any]) -> dict[str, Any]:
        search_dto = SearchTypeSenseLocationsRequest.model_validate({"filters": filters})
        search_result = SearchTypesenseLocations(request_dto=search_dto).run()

        for loc in search_result.data:
            loc.pop("highlights", None)

        main_location = search_result.data[0] if (
                search_result.data[0] and search_result.data[0].get("confidence_score", 0) >= 0.7
        ) else None

        suggestions = [
            loc for loc in search_result.data if loc.get("confidence_score", 0) >= 0.4
        ] if main_location is None else []

        return {
            "main_location": main_location,
            "suggestions": suggestions
        }

    async def _validate_container(self, row: dict[str, Any]) -> None:
        if not row.get("container"):
            self._add_error(row, "container", "Container is required.")
        else:
            self._add_error(row, "container", "Typesense is not enabled for container.")

    async def _validate_commodity(self, row: dict[str, Any]) -> None:
        if not row.get("commodity"):
            self._add_error(row, "commodity", "Commodity is required.")
        else:
            self._add_error(row, "commodity", "Typesense is not enabled for commodity.")

    async def _validate_operator(self, row: dict[str, Any]) -> None:
        if not row.get("operator"):
            self._add_error(row, "operator", "Operator is required.")
        else:
            self._add_error(row, "operator", "Typesense is not enabled for operator.")

    def _validate_validities(self, row: dict[str, Any]) -> None:
        start, end = row.get("validity_start_date"), row.get("validity_end_date")

        if not start:
            self._add_error(row, "validity_start_date", "Validity start date is required.")
        if not end:
            self._add_error(row, "validity_end_date", "Validity end date is required.")
        if start and end and start >= end:
            self._add_error(row, "validity_start_date", "Start date must be before end date.")

    def _validate_validity_basis(self, row: dict[str, Any]) -> None:
        self._validate_enum(row, "validity_basis", SeaFclFreightRateValidityBasis)

    def _validate_services(self, row: dict[str, Any]) -> None:
        services = self._parse_json_field(row, "services", dict)

        if not services:
            return

        errors: dict[str, Any] = {}

        for service, line_items in services.items():
            errors[service] = {}

            if service == 'sea_fcl_freight':
                service_name = 'sea_fcl_freight'
            else:
                service_name = service.split("_", 1)[-1] if "_" in service else service
            valid_services = [s.value for s in ServiceType]

            if service_name not in valid_services:
                service_errors = {
                    "message": f"Invalid service '{service_name}'. ",
                    "suggestions": valid_services
                }

                errors[service] = service_errors
                continue

            for charge_code, line_item_data in line_items["line_items"].items():
                line_item_errors: dict[str, Any] = {}
                errors[service]['line_items'] = {}
                errors[service]['line_items'][charge_code] = {}

                if not line_item_data.get("unit"):
                    line_item_errors["unit"] = {"message": "Unit is required."}

                if not line_item_data.get("currency"):
                    line_item_errors["currency"] = {"message": "Currency is required."}
                else:
                    currency = self._get_currency_value(line_item_data.get("currency"))

                    if not currency:
                        line_item_errors["currency"] = {"message": "Invalid currency."}

                if line_item_data.get("value") is None:
                    line_item_errors["value"] = {"message": "Value is required."}

                if line_item_errors:
                    errors[service]['line_items'][charge_code] = line_item_errors

            payment_term = line_items.get("payment_term")
            valid_terms = [t.value for t in SeaFclFreightRateServicePaymentTerm]

            if not payment_term:
                errors[service]["payment_term"] = {"message": "Payment term is required."}
            elif payment_term not in valid_terms:
                errors[service]["payment_term"] = {
                    "message": f"Invalid payment term '{payment_term}'. ",
                    "suggestions": valid_terms
                }

        if errors:
            row["error"]["services"] = errors

    @staticmethod
    def _get_currency_value(value: str) -> str | None:
        return None
