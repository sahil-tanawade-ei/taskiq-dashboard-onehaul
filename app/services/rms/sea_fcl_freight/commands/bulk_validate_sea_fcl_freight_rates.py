import json
from enum import Enum
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.commodities.commands.search_typesense_commodities import (
    SearchTypesenseCommodities,
)
from utility_app.services.commodities.schemas.search_typesense_commodities import (
    SearchTypeSenseCommoditiesRequest,
)
from utility_app.services.containers.commands.search_typesense_containers import (
    SearchTypesenseContainers,
)
from utility_app.services.containers.schemas.search_typesense_containers import (
    SearchTypeSenseContainersRequest,
)
from utility_app.services.currencies.commands.search_typesense_currencies import (
    SearchTypesenseCurrencies,
)
from utility_app.services.currencies.schemas.search_typesense_currencies import (
    SearchTypeSenseCurrenciesRequest,
)
from utility_app.services.locations.commands.search_typesense_locations import (
    SearchTypesenseLocations,
)
from utility_app.services.locations.schemas.search_typesense_locations import (
    SearchTypeSenseLocationsRequest,
)
from utility_app.services.operators.commands.search_typesense_operators import (
    SearchTypesenseOperatorsShippingLine,
)
from utility_app.services.operators.schemas.search_typesense_operators import (
    SearchTypeSenseOperatorsShippingLineRequest,
)

from app.constants.enums.rms_enums import (
    RateDetailSessionSessionType,
    RateDetailSessionState,
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest, \
    CreateRateDetailSessionResponse
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self._get_rate_detail()

        rate_detail_session = await self._create_rate_detail_session(rate_detail.id)

        csv_manager = CSVManager()
        all_rows = []

        for batch in csv_manager.csv_url_to_json_batches(self.request_dto.csv_url, batch_size=20):
            for idx, row in enumerate(batch):
                row = self._prepare_row(row)
                self._validate_row(row)
                batch[idx] = row

            all_rows.extend(batch)

        csv_url = csv_manager.json_to_csv_url(
            all_rows,
            f"bulk-sea-fcl-freight-rates-validated-{rate_detail.id}.csv"
        )

        await self._update_rate_detail_session(rate_detail_session.id, csv_url)

        return BulkValidateSeaFclFreightRatesResponse.model_validate({
            "rate_detail_id": rate_detail.id,
            "csv_url": csv_url,
        })

    async def _get_rate_detail(self):
        rate_detail = await self.rate_detail_repo.find_by("id", self.request_dto.rate_detail_id)
        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})
        return rate_detail

    @staticmethod
    def _prepare_row(row: dict[str, Any]) -> dict:
        row["error"] = {}
        row["is_valid"] = True

        for k, v in row.items():
            if v in ["", "null", "[]", "{}"]:
                row[k] = None

        return deep_parse_json(row)

    def _validate_row(self, row: dict[str, Any]) -> None:
        self._validate_movement_type(row)
        self._validate_free_days(row, "origin_free_days")
        self._validate_free_days(row, "destination_free_days")
        self._validate_added_services(row)

        self._validate_location_group(row, prefix="origin")
        self._validate_location_group(row, prefix="destination")
        self._validate_movement_via_location(row)

        self._validate_entity(
            row, "container", SearchTypesenseContainers, SearchTypeSenseContainersRequest,
            0.3, 0.2
        )
        self._validate_entity(
            row, "commodity", SearchTypesenseCommodities, SearchTypeSenseCommoditiesRequest,
            0.7, 0.3
        )
        self._validate_entity(
            row, "operator", SearchTypesenseOperatorsShippingLine, SearchTypeSenseOperatorsShippingLineRequest,
            0.3, 0.1
        )

        self._validate_validities(row)
        self._validate_enum(row, "validity_basis", SeaFclFreightRateValidityBasis)
        self._validate_services(row)

        if row["error"]:
            row["error"] = json.dumps(row["error"])
            row["is_valid"] = False

    async def _create_rate_detail_session(self, rate_detail_id: int) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": rate_detail_id,
                "session_type": RateDetailSessionSessionType.VALIDATION,
                "data_format": "csv",
                "content": {"data": None},
                "state": RateDetailSessionState.IN_PROGRESS,
            }
        )
        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()

    @staticmethod
    def _add_error(row: dict[str, Any], field: str, message: str, suggestions: list | None = None) -> None:
        row["error"].setdefault(field, {})
        row["error"][field]["message"] = message
        if suggestions:
            row["error"][field]["suggestions"] = suggestions
        row["is_valid"] = False

    def _validate_enum(self, row: dict[str, Any], field: str, enum_cls: type[Enum]) -> None:
        value = row.get(field)

        possible_values = [str(e.value) for e in enum_cls]

        if not value or value not in possible_values:
            self._add_error(row, field, f"Invalid {field}", possible_values)

    def _validate_entity(self, row, field, search_cls, schema_cls, min_conf: float, suggest_conf: float):
        value = row.get(field)

        if not value:
            self._add_error(row, field, f"{field.capitalize()} is required.")
            return

        if value is None:
            value = ""
        elif not isinstance(value, str):
            value = str(value)

        search_dto = schema_cls.model_validate({"filters": {"search_query": value}})

        result = search_cls(request_dto=search_dto).run()

        for item in result.data:
            item.pop("highlights", None)

        main = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= min_conf) else None

        suggestions = [i for i in result.data if i.get("confidence_score", 0) >= suggest_conf] if not main else []

        if not main:
            self._add_error(row, field, f"Invalid {field}.", suggestions)
        else:
            row[field] = json.dumps(main)

    def _validate_movement_type(self, row: dict[str, Any]) -> None:
        movement_type = row.get("movement_type")

        if movement_type.lower() == 'direct':
            movement_type = SeaFclFreightRateMovementType.DIRECT.value
        elif movement_type.lower() == 'trans':
            movement_type = SeaFclFreightRateMovementType.TRANS.value

        if movement_type not in SeaFclFreightRateMovementType._value2member_map_:
            self._add_error(
                row, "movement_type", f"Invalid movement type: {movement_type}",
                list(SeaFclFreightRateMovementType._value2member_map_)
            )

    def _validate_free_days(self, row: dict[str, Any], key: str) -> None:
        free_days = row[key]

        if not free_days:
            return

        free_day_type = free_days.get("type")
        possible_types = SeaFclFreightRateFreeDaysType._value2member_map_

        if free_day_type not in possible_types:
            self._add_error(row, key, "Invalid free days type", list(possible_types))
            return

        if free_day_type == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days.setdefault("detention_free_days", 0)
            free_days.setdefault("demurrage_free_days", 0)
        elif free_day_type == SeaFclFreightRateFreeDaysType.SPLIT.value:
            free_days.setdefault("total_free_days", 0)

        row[key] = json.dumps(free_days)

    def _validate_added_services(self, row: dict[str, Any]) -> None:
        added_services = row.get("added_services")

        if added_services is None:
            self._add_error(row, "added_services", "Added services is required.")
            return

        valid_services = ServiceType._value2member_map_

        invalid_services = [s for s in added_services if s.lower() not in valid_services]

        if invalid_services:
            self._add_error(
                row, "added_services",
                f"Invalid service(s): {', '.join(invalid_services)}", list(valid_services)
            )

    def _validate_location_group(self, row: dict[str, Any], prefix: str) -> None:
        for idx, facility_types in {
            1: [LocationFacilityType.SEAPORT.value, LocationFacilityType.DEPOT.value, LocationFacilityType.ICD.value],
            2: [LocationFacilityType.SEAPORT.value, LocationFacilityType.ICD.value],
            3: [LocationFacilityType.SEAPORT.value],
        }.items():
            key = f"{prefix}_location{idx}"

            if row.get(key) is None and idx == 1:
                self._add_error(row, key, f"{prefix.capitalize()} location{idx} is required.")
                continue

            if row.get(key):
                filters = {
                    "search_query": row[key],
                    "type": LocationType.FACILITY.value,
                    "facility_type": facility_types
                }

                loc = self._search_location(row, key, filters)

                row[key] = json.dumps(loc["main_location"]) if loc["main_location"] else None

                if not loc["main_location"]:
                    self._add_error(row, key, "Invalid location.", loc["suggestions"])
            if idx > 1 and row.get(key):
                self._validate_transportation_mode(
                    row, f"{prefix}_transportation_mode{idx - 1}",
                )

    def _validate_transportation_mode(self, row: dict[str, Any], key: str) -> None:
        mode = row.get(key)

        if not mode:
            self._add_error(row, key, "Transportation mode is required.")
            return

        possible_modes = [e.value for e in SeaFclFreightRateTransportationMode]

        if mode not in possible_modes:
            self._add_error(row, key, f"Invalid transportation mode: {mode}", possible_modes)

    def _validate_movement_via_location(self, row: dict[str, Any]) -> None:
        key = "movement_via_location"

        if not row.get(key):
            row[key] = None
            return

        movement_via_location = row[key]

        filters = {
            "search_query": movement_via_location,
            "type": LocationType.FACILITY.value,
            "facility_type": [LocationFacilityType.SEAPORT.value]
        }

        loc = self._search_location(row, key, filters)

        row[key] = json.dumps(loc["main_location"]) if loc["main_location"] else None

        if not loc["main_location"]:
            self._add_error(row, key, "Invalid location.", loc["suggestions"])

    @staticmethod
    def _search_location(row, key, filters) -> dict[str, Any]:
        search_dto = SearchTypeSenseLocationsRequest.model_validate({"filters": filters})

        result = SearchTypesenseLocations(request_dto=search_dto).run()

        for loc in result.data:
            loc.pop("highlights", None)

        main_location = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= 0.7) else None

        suggestions = [l for l in result.data if l.get("confidence_score", 0) >= 0.4] if not main_location else []

        return {"main_location": main_location, "suggestions": suggestions}

    def _validate_validities(self, row: dict[str, Any]) -> None:
        start, end = row.get("validity_start_date"), row.get("validity_end_date")

        if not start:
            self._add_error(row, "validity_start_date", "Validity start date is required.")
        if not end:
            self._add_error(row, "validity_end_date", "Validity end date is required.")
        if start and end and start >= end:
            self._add_error(row, "validity_start_date", "Start date must be before end date.")

    def _validate_services(self, row: dict[str, Any]) -> None:
        services = row.get("services")

        if not services:
            return

        errors = {}

        valid_services = [s.value for s in ServiceType]

        for service, data in services.items():
            service_name = ServiceType.SEA_FCL_FREIGHT.value if (
                    service == ServiceType.SEA_FCL_FREIGHT.value
            ) else service.split("_", 1)[-1]

            if service_name not in valid_services:
                errors[service] = {"message": f"Invalid service '{service_name}'", "suggestions": valid_services}
                continue

            for code, item in data.get("line_items", {}).items():
                line_error = {}

                if not item.get("unit"):
                    line_error["unit"] = {"message": "Unit is required."}
                if not item.get("currency"):
                    line_error["currency"] = {"message": "Currency is required."}
                else:
                    currency = self._get_currency_value(item["currency"])

                    if currency["main_currency"]:
                        item["currency"] = currency["main_currency"]["alphabetic_code"]
                    else:
                        line_error["currency"] = {
                            "message": "Invalid currency.", "suggestions": currency["suggestions"]
                        }
                if item.get("value") is None:
                    line_error["value"] = {"message": "Value is required."}
                if line_error:
                    errors.setdefault(service, {}).setdefault("line_items", {})[code] = line_error

            payment_term = data.get("payment_term")

            valid_terms = [t.value for t in SeaFclFreightRateServicePaymentTerm]

            if not payment_term:
                errors.setdefault(service, {})["payment_term"] = {"message": "Payment term is required."}
            elif payment_term not in valid_terms:
                errors.setdefault(service, {})["payment_term"] = {
                    "message": f"Invalid payment term '{payment_term}'",
                    "suggestions": valid_terms
                }
        if errors:
            row["error"]["services"] = json.dumps(errors)

    @staticmethod
    def _get_currency_value(value: str) -> dict[str, Any]:
        dto = SearchTypeSenseCurrenciesRequest.model_validate({"filters": {"search_query": value}})

        result = SearchTypesenseCurrencies(request_dto=dto).run()

        for c in result.data:
            c.pop("highlights", None)

        main = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= 0.2) else None

        suggestions = [c for c in result.data if not main and c.get("confidence_score", 0) >= 0.1]

        return {"main_currency": main, "suggestions": suggestions}

    async def _update_rate_detail_session(self, rate_detail_session_id: int, csv_url: str) -> None:
        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": csv_url}},
            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()
