import json
from enum import Enum
import copy
from typing import Any
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.extensions.utils.read_file import ReadFile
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
    RateDetailSessionState,
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis, SeaFclFreightRateServiceRateSourceType, RmsDataMatchingResultEntityType,
    RmsDataMatchingResultState
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.get_mandatory_service_charge_codes import GetMandatoryServiceChargeCodes
from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.schemas.list_tenant_commodities import ListTenantCommoditiesRequestDto
from app.services.containers.commands.list_tenant_containers import ListTenantContainers
from app.services.containers.schemas.list_tenant_containers import ListTenantContainersRequestDto
from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.operators.schemas.list_tenant_operators import ListTenantOperatorsRequestDto
from app.services.rms.commands.create_rms_data_matching_result import CreateRmsDataMatchingResult
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.rms_data_matching_result_schema import RmsDataMatchingResultCreate

from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.utils.fuzzy_matcher import FuzzyMatcher
from app.utils.json_helper import deep_parse_json, stringify_row_values, get_int_value


class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.mandatory_service_charge_codes = None

    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self._get_rate_detail()

        await self.set_mandatory_service_charge_codes()

        csv_manager = CSVManager()

        read_file = ReadFile(self.request_dto.csv_url)

        new_df = pd.DataFrame()

        file_data = read_file.read_csv_in_batches(chunksize=5)
        count = 0
        for chunk in file_data:
            batch = self._prepare_batch(chunk)

            for idx, row in batch.iterrows():
                count += 1

                print(f"Processing row {count}")
                print(f"Processing row {count}")

                print(f"Processing row {count}")
                print(f"Processing row {count}")
                print(f"Processing row {count}")
                print(f"Processing row {count}")

                row = self._prepare_row(row)
                row_copy = copy.deepcopy(row)

                row_copy = await self._validate_row(row_copy)
                new_df = pd.concat([new_df, pd.DataFrame([row_copy])], ignore_index=True)

        csv_url = csv_manager.df_to_csv_url(
            new_df,
            f"bulk-sea-fcl-freight-rates-validated-{rate_detail.id}.csv"
        )

        if self.request_dto.rate_detail_session_id:
            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id, csv_url)

        await self.db_session.commit()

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
    def _prepare_row(row) -> dict:
        row = row.to_dict()
        for k, v in row.items():
            if v in ["", "null", "[]", "{}"]:
                row[k] = None

        return deep_parse_json(row)

    @staticmethod
    def _prepare_batch(batch):
        batch["error"] = pd.Series([{}] * len(batch), index=batch.index)
        batch["is_valid"] = pd.Series([True] * len(batch), index=batch.index)
        batch['row_uniq_id'] = batch.apply(lambda _: str(BulkValidateSeaFclFreightRates._generate_random_uuid()),
                                           axis=1)
        return batch

    async def _validate_row(self, row: dict[str, Any]) -> dict[str, Any]:
        self._validate_movement_type(row)
        self._validate_validity_basis(row)
        await self._validate_free_days(row, "origin_free_days")
        await self._validate_free_days(row, "destination_free_days")
        await self._validate_added_services(row)
        await self._validate_origin_location(row)
        await self._validate_destination_location(row)
        await self._validate_movement_via_location(row)

        await self._validate_entity(
            row, "container", SearchTypesenseContainers, SearchTypeSenseContainersRequest,
            0.3, 0.2
        )
        await self._validate_entity(
            row, "commodity", SearchTypesenseCommodities, SearchTypeSenseCommoditiesRequest,
            0.7, 0.3
        )
        await self._validate_entity(
            row, "operator", SearchTypesenseOperatorsShippingLine, SearchTypeSenseOperatorsShippingLineRequest,
            0.3, 0.1
        )
        await self._validate_validities(row)
        await self._validate_enum(row, "validity_basis", SeaFclFreightRateValidityBasis)
        await self._validate_services(row)

        if row["error"]:
            row["error"] = json.dumps(row["error"])
        return row

    async def _validate_entity(self, row, field, search_cls, schema_cls, min_conf: float, suggest_conf: float):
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
            row[field] = value
        else:
            main = await self.set_tenant_entity_id(field, main)
            main['is_auto_detected'] = True
            row[field] = json.dumps(main)

    def _validate_movement_type(self, row: dict[str, Any]) -> None:
        movement_type = str(row.get("movement_type") or "").lower()
        values = list(SeaFclFreightRateMovementType._value2member_map_)
        breakpoint()
        if movement_type not in values:
            movement_type = FuzzyMatcher(values).get_best_match(movement_type)
        if movement_type in values:
            row["movement_type"] = movement_type
        else:
            self._add_error(
                row, "movement_type", f"Invalid movement type: {movement_type}",
                list(SeaFclFreightRateMovementType._value2member_map_)
            )

    def _validate_validity_basis(self, row):
        validity_basis = str(row.get("validity_basis") or "").lower()
        values = list(SeaFclFreightRateValidityBasis._value2member_map_)

        if validity_basis not in values:
            validity_basis = FuzzyMatcher(values).get_best_match(validity_basis)

        if validity_basis in values:
            row["validity_basis"] = validity_basis
        else:
            self._add_error(
                row, "validity_basis", f"Invalid validity basis: {validity_basis}",
                list(SeaFclFreightRateValidityBasis._value2member_map_)
            )

    async def _validate_free_days(self, row: dict[str, Any], key: str) -> None:
        free_days = row[key]

        if not free_days:
            return

        free_day_type = free_days.get("type")
        possible_types = SeaFclFreightRateFreeDaysType._value2member_map_

        if free_day_type not in possible_types:
            free_day_type = FuzzyMatcher(possible_types).get_best_match(free_day_type)

        if free_day_type not in possible_types:
            self._add_error(row, key, "Invalid free days type", list(possible_types))
            return

        if free_day_type == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days.setdefault("detention_free_days", 0)
            free_days.setdefault("demurrage_free_days", 0)
        elif free_day_type == SeaFclFreightRateFreeDaysType.SPLIT.value:
            free_days.setdefault("total_free_days", 0)

        row[key] = json.dumps(free_days)

    async def _validate_added_services(self, row: dict[str, Any]) -> None:
        added_services = row.get("added_services")

        if added_services is None:
            self._add_error(row, "added_services", "Added services is required.")

        row["added_services"] = json.dumps(added_services)

        return
        # valid_services = {k: v for k, v in ServiceType._value2member_map_.items() if k != "HAULAGE_FREIGHT"}

        # invalid_services = [s for s in added_services if s.lower() not in valid_services]

        # if invalid_services:
        #     self._add_error(
        #         row, "added_services",
        #         f"Invalid service(s): {', '.join(invalid_services)}", list(valid_services)
        #     )

    @staticmethod
    def _set_rate_source_type(data, mandatory_codes):
        source = data.get("source")

        if not source:
            data['source'] = {}

        query = data.get('source').get('rate_source_type')
        values = list(SeaFclFreightRateServiceRateSourceType._value2member_map_)

        if query not in values:
            rate_source_type = FuzzyMatcher(values).get_best_match(query)
        else:
            rate_source_type = query

        if rate_source_type in values:
            data["source"]['rate_source_type'] = rate_source_type
        else:
            line_items = data.get("line_items")
            is_manual_source = False
            for charge, val in line_items.items():
                keys = val.keys()
                if charge in mandatory_codes and ('currency' in keys) or ('value' in keys):
                    is_manual_source = True
                    break

            data["source"][
                'rate_source_type'] = SeaFclFreightRateServiceRateSourceType.MANUAL_INPUT.value if is_manual_source else SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value

    async def _validate_origin_location(self, row) -> None:
        key_mappings = {
            "origin_location1": [LocationFacilityType.DEPOT.value],
            "origin_location2": [LocationFacilityType.ICD.value],
            "origin_location3": [LocationFacilityType.SEAPORT.value],
        }
        origin_location1 = row.get("origin_location1")
        origin_location2 = row.get("origin_location2")
        origin_location3 = row.get("origin_location3")

        for key, facility_type in key_mappings.items():
            val = row[key]

            if not val:
                row[key] = None
                continue

            filters = {
                "search_query": val,
                "type": LocationType.FACILITY.value,
                "facility_type": facility_type
            }

            loc = self._search_location(row, key, filters)

            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value, entity_sub_type = facility_type[0],  query=val, result= loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True
                row[key] = json.dumps(loc["main_location"])

            if not loc["main_location"]:
                self._add_error(row, key, f"location {val} is not found", loc["suggestions"])

        if not origin_location3:
            self._add_error(row, 'origin_location3', f"Seaport name is required")

        # validate transportation modes
        origin_transportation_mode1 = row.get("origin_transportation_mode1")
        origin_transportation_mode2 = row.get("origin_transportation_mode2")
        # 1
        if origin_location1 and origin_location2 and origin_location3:
            self._validate_transportation_mode(
                row, "origin_transportation_mode1",
            )

            self._validate_transportation_mode(
                row, "origin_transportation_mode2",
            )
            return

        # 2
        if not origin_location1 and origin_location2 and origin_location3:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif (not origin_transportation_mode1 and not origin_transportation_mode2):
                self._add_error(row, 'origin_transportation_mode2', "Transportation mode is required.")
            return

        # 3
        if origin_location1 and not origin_location2 and origin_location3:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None

            elif (not origin_transportation_mode1 and not origin_transportation_mode2):
                self._add_error(row, 'origin_transportation_mode1', "Transportation mode is required.")
            return

        if not origin_location1 and not origin_location2 and origin_location3:
            row['origin_transportation_mode1'] = None
            row['origin_transportation_mode2'] = None
            return

        # 4

        # 5
        if origin_location1 and not origin_location2 and origin_location3:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None

            elif (not origin_transportation_mode1 and not origin_transportation_mode2):
                self._add_error(row, 'origin_transportation_mode1', "Transportation mode is required.")
            return

        # 6
        if origin_location1 and not origin_location2 and not origin_location3:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif (not origin_transportation_mode2 and not origin_transportation_mode1):
                self._add_error(row, 'origin_transportation_mode1', "Transportation mode is required.")
            return
        # 7
        if not origin_location1 and origin_location2 and not origin_location3:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None
            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif not origin_transportation_mode2 and not origin_transportation_mode1:
                self._add_error(row, 'origin_transportation_mode2', "Transportation mode is required.")
            return

    async def _validate_destination_location(self, row) -> None:
        key_mappings = {
            "destination_location1": [LocationFacilityType.DEPOT.value],
            "destination_location2": [LocationFacilityType.ICD.value],
            "destination_location3": [LocationFacilityType.SEAPORT.value],
        }
        destination_location1 = row.get("destination_location1")
        destination_location2 = row.get("destination_location2")
        destination_location3 = row.get("destination_location3")

        for key, facility_type in key_mappings.items():
            val = row[key]

            if not val:
                row[key] = None
                continue

            filters = {
                "search_query": val,
                "type": LocationType.FACILITY.value,
                "facility_type": facility_type
            }

            loc = self._search_location(row, key, filters)
            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value, entity_sub_type = facility_type[0],  query=val, result= loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True
                row[key] = json.dumps(loc["main_location"])

            if not loc["main_location"]:
                row[key] = val
                self._add_error(row, key, f"location {val} is not found", loc["suggestions"])

        if not destination_location3:
            self._add_error(row, 'destination_location3', f"Seaport name is required")

        # validate transportation modes
        destination_transportation_mode1 = row.get("destination_transportation_mode1")
        destination_transportation_mode2 = row.get("destination_transportation_mode2")
        # 1
        if destination_location1 and destination_location2 and destination_location3:
            self._validate_transportation_mode(
                row, "destination_transportation_mode1",
            )

            self._validate_transportation_mode(
                row, "destination_transportation_mode2",
            )
            return

        # 2
        if not destination_location1 and destination_location2 and destination_location3:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif (not destination_transportation_mode1 and not destination_transportation_mode2):
                self._add_error(row, 'destination_transportation_mode2', "Transportation mode is required.")
            return

        # 3
        if destination_location1 and not destination_location2 and destination_location3:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None

            elif (not destination_transportation_mode1 and not destination_transportation_mode2):
                self._add_error(row, 'destination_transportation_mode1', "Transportation mode is required.")
            return

        if not destination_location1 and not destination_location2 and destination_location3:
            row['destination_transportation_mode1'] = None
            row['destination_transportation_mode2'] = None
            return

        # 4

        # 5
        if destination_location1 and not destination_location2 and destination_location3:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None

            elif (not destination_transportation_mode1 and not destination_transportation_mode2):
                self._add_error(row, 'destination_transportation_mode1', "Transportation mode is required.")
            return

        # 6
        if destination_location1 and not destination_location2 and not destination_location3:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif (not destination_transportation_mode2 and not destination_transportation_mode1):
                self._add_error(row, 'destination_transportation_mode1', "Transportation mode is required.")
            return
        # 7
        if not destination_location1 and destination_location2 and not destination_location3:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None
            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, f"destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif not destination_transportation_mode2 and not destination_transportation_mode1:
                self._add_error(row, 'destination_transportation_mode2', "Transportation mode is required.")
            return

    async def \
            _validate_location_group(self, row: dict[str, Any], prefix: str) -> None:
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

    def _validate_transportation_mode(self, row: dict[str, Any], key: str):
        mode = row.get(key)

        if not mode:
            self._add_error(row, key, "Transportation mode is required.")
            return

        possible_modes = [e.value for e in SeaFclFreightRateTransportationMode]

        if mode not in possible_modes:
            mode = FuzzyMatcher(possible_modes).get_best_match(mode)
        if mode not in possible_modes:
            self._add_error(row, key, f"Invalid transportation mode {row.get(key)}.")
        else:
            row[key] = mode
        return row

    async def _validate_movement_via_location(self, row: dict[str, Any]) -> None:
        key = "movement_via_location"
        val = row.get(key)
        movement_type = row.get("movement_type")

        if not val:
            if movement_type == SeaFclFreightRateMovementType.TRANS.value:
                self._add_error(row, key, "Movement via ports is required in case of trans shipment.")
            return

        if movement_type == SeaFclFreightRateMovementType.DIRECT.value and val:
            self._add_error(row, key, "Movement via ports should be empty in case of direct shipment.")
            return

        filters = {
            "search_query": val,
            "type": LocationType.FACILITY.value,
            "facility_type": [LocationFacilityType.SEAPORT.value]
        }

        loc = self._search_location(row, key, filters)

        await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                entity_sub_type=LocationFacilityType.SEAPORT.value, query=val, result=loc["main_location"])

        if loc["main_location"]:
            country_ids = self._get_location_country_ids(row)
            country_id = int(loc["main_location"].get('country_id'))

            row[key] = json.dumps(loc["main_location"])

            if country_id in country_ids:
                self._add_error(row, key,
                                "Movement via port country should be different from origin/destination country.")
        else:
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

    @staticmethod
    def _get_location_country_ids(row) -> set[int]:
        location_keys = ['origin_location1', 'origin_location2', 'origin_location3', 'destination_location1',
                         'destination_location2', 'destination_location3']

        country_ids = set()

        for key in location_keys:
            location = row.get(key)
            if location:
                try:
                    location_data = json.loads(location)
                except:
                    continue
                country_id = location_data.get('country_id')
                if country_id:
                    country_ids.add(int(country_id))
        return country_ids

    async def _validate_validities(self, row: dict[str, Any]) -> None:
        start_date, end_date = row.get("validity_start_date"), row.get("validity_end_date")

        if start_date:
            start_date = FuzzyMatcher().get_valid_date(start_date)

        if start_date:
            row['validity_start_date'] = start_date
        else:
            self._add_error(row, "validity_start_date", "Validity start date is required.")

        if end_date:
            end_date = FuzzyMatcher().get_valid_date(end_date)

        if end_date:
            row['validity_end_date'] = end_date
        else:
            self._add_error(row, "validity_end_date", "Validity end date is required.")

        if start_date and end_date and start_date >= end_date:
            self._add_error(row, "validity_start_date", "Start date must be before end date.")

    async def _validate_enum(self, row: dict[str, Any], field: str, enum_cls: type[Enum]) -> None:
        value = row.get(field)

        if value is None:
            return

        if not isinstance(value, str):
            value = str(value)

        if value.lower() in [e.value for e in enum_cls]:
            row[field] = value
            return

        suggestions = [e.value for e in enum_cls if e.value.startswith(value.lower())]

        self._add_error(row, field, f"Invalid {field}.", suggestions)

    async def _validate_services(self, row: dict[str, Any]) -> None:
        services = row.get("services")

        if not services:
            return

        errors = {}

        valid_services = [s.value for s in ServiceType]

        is_valid = row.get('is_valid')

        for service, data in services.items():
            service_name = ServiceType.SEA_FCL_FREIGHT.value if (
                    service == ServiceType.SEA_FCL_FREIGHT.value
            ) else service.split("_", 1)[-1]

            mandatory_codes = self.mandatory_service_charge_codes.get(service_name, [])

            if service != ServiceType.SEA_FCL_FREIGHT.value:
                self._set_rate_source_type(data, mandatory_codes)

            if service_name not in valid_services:
                is_valid = False
                errors[service] = {"message": f"Invalid service '{service_name}'", "suggestions": valid_services}
                continue

            for code, item in data.get("line_items", {}).items():
                line_error = {}
                rate_source_type = data.get('source', {}).get('rate_source_type')
                keys = item.keys()

                if ('currency' not in keys) and ('value' not in keys) and code not in mandatory_codes:
                    continue

                if service != ServiceType.SEA_FCL_FREIGHT.value and rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value:
                    self.validate_included_line_items(item, line_error)
                else:
                    await self.validate_mandatory_line_items(item, line_error, is_valid)

                if line_error:
                    is_valid = False
                    errors.setdefault(service, {}).setdefault("line_items", {})[code] = line_error

            payment_term = data.get("payment_term")

            valid_terms = [t.value for t in SeaFclFreightRateServicePaymentTerm]

            if not payment_term:
                is_valid = False
                errors.setdefault(service, {})["payment_term"] = {"message": "Payment term is required."}
            elif payment_term not in valid_terms:
                is_valid = False
                errors.setdefault(service, {})["payment_term"] = {
                    "message": f"Invalid payment term '{payment_term}'",
                    "suggestions": valid_terms
                }

        row['services'] = json.dumps(row['services'])
        row['is_valid'] = is_valid
        if errors:
            row["error"]["services"] = errors

    async def set_mandatory_service_charge_codes(self):
        command = GetMandatoryServiceChargeCodes(db_session=self.db_session)
        self.mandatory_service_charge_codes = await command.execute()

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

    def _add_error(self, row: dict[str, Any], field: str, message: str, suggestions: list | None = None) -> None:
        row["error"].setdefault(field, {})
        row["error"][field]["message"] = message
        if suggestions:
            row["error"][field]["suggestions"] = suggestions
        row["is_valid"] = False

    async def set_tenant_entity_id(self, field: str, main) -> None:
        if field == 'container':
            from app.services.containers.schemas.list_tenant_containers import AllowedFilterFields
            filters = AllowedFilterFields(utility_container_id=main['id'])
            dto = ListTenantContainersRequestDto(filters=filters)
            res = await ListTenantContainers(request_dto=dto, db_session=self.db_session).execute()
            matched = None
            for item in res.data:
                if getattr(item, 'utility_container_id', None) == int(main['id']):
                    matched = item
                    break
            main['utility_container_id'] = main['id']

            main['id'] = matched.id if matched else None
            return main

        if field == 'commodity':
            from app.services.commodities.schemas.list_tenant_commodities import AllowedFilterFields
            filters = AllowedFilterFields(utility_commodity_id=main['id'])
            dto = ListTenantCommoditiesRequestDto(filters=filters)
            res = await ListTenantCommodities(request_dto=dto, db_session=self.db_session).execute()
            matched = None

            for item in res.data:
                if getattr(item, 'utility_commodity_id', None) == int(main['id']):
                    matched = item
                    break
            main['utility_commodity_id'] = main['id']

            main['id'] = matched.id if matched else None
            return main

        if field == 'operator':
            from app.services.operators.schemas.list_tenant_operators import AllowedFilterFields
            filters = AllowedFilterFields(utility_operator_id=main['id'])
            dto = ListTenantOperatorsRequestDto(filters=filters)
            res = await ListTenantOperators(request_dto=dto, db_session=self.db_session).execute()
            matched = None
            for item in res.data:
                if getattr(item, 'utility_operator_id', None) == int(main['id']):
                    matched = item
                    break

            main['utility_operator_id'] = main['id']

            main['id'] = matched.id if matched else None

            return main

    async def validate_mandatory_line_items(self, item, line_error, is_valid) -> None:

        if not item.get("unit"):
            line_error["unit"] = {"message": "Unit is required."}

        if not item.get("currency"):
            line_error["currency"] = {"message": "Currency is required."}
        else:
            currency = self._get_currency_value(item["currency"])

            if currency["main_currency"]:
                item["currency"] = currency["main_currency"]
            else:
                line_error["currency"] = {
                    "message": "Invalid currency.", "suggestions": currency["suggestions"]
                }

        value = item.get("value")

        if value:
            if not get_int_value(value):
                is_valid = False
                line_error["value"] = {"message": "Value must be a Number."}
        else:
            is_valid = False
            line_error["value"] = {"message": "Value is required."}
        return is_valid

    @staticmethod
    def validate_included_line_items(item, line_error):
        if item.get('value'):
            line_error['value'] = {"message": "Already included in freight, value must be empty."}
        if item.get('currency'):
            line_error['currency'] = {"message": "Already included in freight, currency must be empty."}

    @staticmethod
    def _generate_random_uuid() -> str:
        import uuid
        return str(uuid.uuid4())

    @staticmethod
    def _get_location_key(prefix: str, seq: int) -> str:
        return f"{prefix}_location{seq}"

    async def _create_data_matching_result(self, entity_type: str, entity_sub_type: str | None, query: str,
                                           result: dict[str, Any] | None) -> None:

        matching_score = None
        state = RmsDataMatchingResultState.NOT_FOUND.value

        if result:
            matching_score = result.get('confidence_score')
            state = RmsDataMatchingResultState.MATCHED.value

        dto = {"entity_type": entity_type,
         "query": query,
         "result": result,
         "matching_score": matching_score,
         "entity_sub_type": entity_sub_type,
         "state": state}

        request_dto = RmsDataMatchingResultCreate.model_validate(dto)
        CreateRmsDataMatchingResult.delay(request_dto.to_dict())
        #await CreateRmsDataMatchingResult(request_dto = request_dto, db_session=self.db_session).run()

