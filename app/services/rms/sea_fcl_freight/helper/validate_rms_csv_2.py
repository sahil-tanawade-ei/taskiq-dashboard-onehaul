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
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis, SeaFclFreightRateServiceRateSourceType, RmsDataMatchingResultEntityType,
    RmsDataMatchingResultState
)

from app.services.charge_codes.commands.get_mandatory_service_charge_codes import GetMandatoryServiceChargeCodes
from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.schemas.list_tenant_commodities import ListTenantCommoditiesRequestDto
from app.services.containers.commands.list_tenant_containers import ListTenantContainers
from app.services.containers.schemas.list_tenant_containers import ListTenantContainersRequestDto
from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.operators.schemas.list_tenant_operators import ListTenantOperatorsRequestDto
from app.services.rms.commands.create_rms_data_matching_result import CreateRmsDataMatchingResult
from app.services.rms.schemas.rms_data_matching_result_schema import RmsDataMatchingResultCreate

from app.utils.fuzzy_matcher import FuzzyMatcher
from app.utils.json_helper import get_int_value, deep_parse_json


class ValidateRmsCsv2:
    def __init__(self, db_session=AsyncSession):
        self.db_session = db_session

    async def _validate_row(self, row: dict[str, Any]) -> dict[str, Any]:
        self.errors_count = 0

        await self.set_mandatory_service_charge_codes()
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

        await self._validate_services(row)

        row['errors_count'] = self.errors_count
        return row

    def _validate_movement_type(self, row: dict[str, Any]) -> None:
        movement_type = row.get("movement_type") or {}
        movement_type = str(movement_type.get("user_input") or "").lower()

        values = list(SeaFclFreightRateMovementType._value2member_map_)

        if movement_type not in values:
            movement_type = FuzzyMatcher(values).get_best_match(movement_type)
        if movement_type in values:
            row["movement_type"] = {"user_input": movement_type}
        else:
            self._add_row_error(row, 'movement_type', f"Invalid movement type: {movement_type}", values)

        row['movement_type'] = row["movement_type"]

    def _validate_validity_basis(self, row):
        validity_basis_data = row.get("validity_basis")

        if not validity_basis_data:
            validity_basis_data = {"user_input": None}
            row["validity_basis"] = validity_basis_data

        if row["validity_basis"].get('one_assist'):
            return

        validity_basis = validity_basis_data.get("user_input")

        values = list(SeaFclFreightRateValidityBasis._value2member_map_)

        if validity_basis not in values:
            validity_basis = FuzzyMatcher(values).get_best_match(validity_basis)

        if validity_basis in values:
            row["validity_basis"] = {"user_input": validity_basis}
        else:
            self._add_row_error(row, 'validity_basis', f"Invalid validity basis: {validity_basis}", values)
        row['validity_basis'] = row["validity_basis"]

    async def _validate_free_days(self, row: dict[str, Any], key: str) -> None:
        free_days = row[key]

        if not free_days:
            return

        free_day_type = free_days.get("type") or {}
        user_input = free_days.get("user_input")

        user_input = str(user_input.lower()) if user_input else ""

        possible_types = list(SeaFclFreightRateFreeDaysType._value2member_map_)

        if user_input not in possible_types:
            user_input = FuzzyMatcher(possible_types).get_best_match(user_input)

        if user_input not in possible_types:
            free_day_type = self._add_nested_data_error(row, data=free_day_type, message=f"Invalid free days type",
                                                        suggestions=possible_types)

            row[key]['type'] = free_day_type

        if user_input == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days.setdefault("detention_free_days", {"user_input": 0})
            free_days.setdefault("demurrage_free_days", {"user_input": 0})
        elif user_input == SeaFclFreightRateFreeDaysType.SPLIT.value:
            free_days.setdefault("total_free_days", {"user_input": 0})

        row[key] = free_days

    async def _validate_added_services(self, row: dict[str, Any]) -> None:
        added_services = row.get("added_services")

        row["added_services"] = added_services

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
            val = (row.get(key) or {}).get('user_input')

            if not val:
                row[key] = None
                continue

            filters = {
                "search_query": str(val),
                "type": LocationType.FACILITY.value,
                "facility_type": facility_type
            }

            loc = self._search_location(filters)
            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                    entity_sub_type=facility_type[0], query=val,
                                                    result=loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True
                row[key] = loc["main_location"]

            if not loc["main_location"]:
                row[key] = row.get(key)
                self._add_row_error(row, key, f"location {val} is not found", suggestions=loc["suggestions"])

        if not destination_location3:
            self._add_row_error(row, 'destination_location3', f"Seaport name is required", suggestions=None)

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
            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row, 'destination_transportation_mode2', "Transportation mode is required.",
                                    suggestions=None)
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

            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row, 'destination_transportation_mode1', "Transportation mode is required.",
                                    suggestions=None)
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

            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row, 'destination_transportation_mode1', "Transportation mode is required.",
                                    suggestions=None)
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
            elif not destination_transportation_mode2 and not destination_transportation_mode1:
                self._add_row_error(row, 'destination_transportation_mode1', "Transportation mode is required.",
                                    suggestions=None)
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
                self._add_row_error(row, 'destination_transportation_mode2', "Transportation mode is required.",
                                    suggestions=None)
            return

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
            val = (row.get(key) or {}).get('user_input')

            if not val or (row.get(key) or {}).get('is_auto_detected'):
                row[key] = None
                continue

            filters = {
                "search_query": str(val),
                "type": LocationType.FACILITY.value,
                "facility_type": facility_type
            }

            loc = self._search_location(filters)

            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                    entity_sub_type=facility_type[0], query=val,
                                                    result=loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True

                row[key] = loc["main_location"]

            if not loc["main_location"]:
                row[key] = row.get(key)
                self._add_row_error(row, key, f"location {val} is not found", loc["suggestions"])
                row[key] = row[key]

        if not origin_location3:
            self._add_row_error(row, 'origin_location3', f"Seaport name is required", suggestions=None)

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
            elif not origin_transportation_mode1 and not origin_transportation_mode2:
                self._add_row_error(row, 'origin_transportation_mode2', "Transportation mode is required.",
                                    suggestions=None)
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

            elif not origin_transportation_mode1 and not origin_transportation_mode2:

                self._add_row_error(row, 'origin_transportation_mode1', "Transportation mode is required.",
                                    suggestions=None)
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

            elif not origin_transportation_mode1 and not origin_transportation_mode2:
                self._add_row_error(row, 'origin_transportation_mode1', "Transportation mode is required.",
                                    suggestions=None)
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
            elif not origin_transportation_mode2 and not origin_transportation_mode1:
                self._add_row_error(row, 'origin_transportation_mode1', "Transportation mode is required.", suggestions=None)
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
                self._add_row_error(row, 'origin_transportation_mode2', "Transportation mode is required.", suggestions=None)
            return

    async def _validate_movement_via_location(self, row: dict[str, Any]) -> None:
        key = "movement_via_location"

        val = (row.get(key) or {}).get('user_input')

        movement_type = (row.get("movement_type") or {}).get('user_input')

        if not val:
            if movement_type == SeaFclFreightRateMovementType.TRANS.value:
                self._add_row_error(row, key, "Movement via ports is required in case of trans shipment.",
                                    suggestions=None)
            return

        if movement_type == SeaFclFreightRateMovementType.DIRECT.value and val:
            self._add_row_error(row, key,
                                "Movement via ports should be empty in case of direct shipment.", suggestions=None)

            return

        filters = {
            "search_query": str(val),
            "type": LocationType.FACILITY.value,
            "facility_type": [LocationFacilityType.SEAPORT.value]
        }

        loc = self._search_location(filters)

        await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                entity_sub_type=LocationFacilityType.SEAPORT.value, query=val,
                                                result=loc["main_location"])

        if loc["main_location"]:
            country_ids = self._get_location_country_ids(row)
            country_id = int(loc["main_location"].get('country_id'))

            row[key] = loc["main_location"]

            if country_id in country_ids:
                self._add_row_error(row, key,
                                    "Movement via port country should be different from origin/destination country.",
                                    suggestions=None)

        else:
            self._add_row_error(row, key,
                                "Invalid location.", suggestions=loc["suggestions"])

    async def _validate_entity(self, row, field, search_cls, schema_cls, min_conf: float, suggest_conf: float):
        data = row.get(field) or {}

        if data.get('one_assist'):
            return

        value = data.get('user_input')

        if not row.get(field):
            row[field] = {}

        if not value:
            row[field]['user_input'] = None
            self._add_row_error(row, field,
                                f"{field.capitalize()} is required.", suggestions=None)
            return

        if value is None:
            value = ""
        elif not isinstance(value, str):
            value = str(value)

        search_dto = schema_cls.model_validate({"filters": {"search_query": str(value)}})

        result = search_cls(request_dto=search_dto).run()

        for item in result.data:
            item.pop("highlights", None)

        main = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= min_conf) else None

        suggestions = [i for i in result.data if i.get("confidence_score", 0) >= suggest_conf] if not main else []

        if not main:
            self._add_row_error(row, field,
                                f"Invalid {field}.", suggestions=suggestions)
            row[field] = value
        else:
            main = await self.set_tenant_entity_id(field, main)
            main['is_auto_detected'] = True
            row[field] = main

    async def _validate_validities(self, row: dict[str, Any]) -> None:
        start_date = row.get("validity_start_date") or {}
        end_date = row.get("validity_end_date") or {}

        start_date_input = start_date.get("user_input")

        if start_date_input:
            start_date_input = FuzzyMatcher().get_valid_date(start_date)

        if start_date_input:
            row['validity_start_date'] = {"user_input": start_date_input}
        else:
            self._add_row_error(row, 'validity_start_date',
                                "Validity start date is required.", suggestions=None)

        end_date_input = end_date.get("user_input")

        if end_date_input:
            end_date_input = FuzzyMatcher().get_valid_date(end_date)

        if end_date_input:
            row['validity_end_date'] = end_date_input
        else:
            self._add_row_error(row, 'validity_end_date',
                                "Validity end date is required.", suggestions=None)

        if start_date_input and end_date_input and start_date_input >= end_date_input:
            self._add_row_error(row, 'validity_start_date',
                                "Start date must be before the end date.", suggestions=None)

    async def _validate_services(self, row: dict[str, Any]) -> None:
        services = row.get("services")

        if not services:
            return

        valid_services = [s.value for s in ServiceType]

        for service, data in services.items():

            service_name = ServiceType.SEA_FCL_FREIGHT.value if (
                    service == ServiceType.SEA_FCL_FREIGHT.value
            ) else service.split("_", 1)[-1]

            mandatory_codes = self.mandatory_service_charge_codes.get(service_name, [])

            if service != ServiceType.SEA_FCL_FREIGHT.value:
                self._set_rate_source_type(data, mandatory_codes)

            if service_name not in valid_services:
                self._add_nested_data_error(row, data, f"Invalid service '{service_name}'", suggestions=valid_services)
                continue

            for code, item in (data.get("line_items") or {}).items():
                rate_source_type = (data.get('source', {}).get('rate_source_type') or {}).get('user_input')
                keys = list(item.keys())

                if ('currency' not in keys) and ('value' not in keys) and code not in mandatory_codes:
                    continue

                if service != ServiceType.SEA_FCL_FREIGHT.value and rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value:
                    self.validate_included_line_items(row, item)
                else:
                    await self.validate_mandatory_line_items(row, item)

            payment_term = (data.get("payment_term") or {}).get('user_input')

            valid_terms = [t.value for t in SeaFclFreightRateServicePaymentTerm]

            if not payment_term:
                terms = self._add_nested_data_error(row, data['payment_term'], f"payment term is required",
                                                    suggestions=valid_terms)
                data['payment_term'] = terms

            elif payment_term not in valid_terms:
                terms = self._add_nested_data_error(row, data['payment_term'], f"invalid payment term",
                                                    suggestions=valid_terms)
                data['payment_term'] = terms
            else:
                continue

        def safe_copy(obj, _seen=None):
            if _seen is None:
                _seen = set()
            obj_id = id(obj)
            if obj_id in _seen:
                return None
            _seen.add(obj_id)
            if isinstance(obj, dict):
                return {k: safe_copy(v, _seen) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [safe_copy(v, _seen) for v in obj]
            else:
                return obj

        cleaned_services = safe_copy(row['services'])
        json_str = json.dumps(cleaned_services, indent=2)
        row['services'] = cleaned_services

    @staticmethod
    def _search_location(filters) -> dict[str, Any]:
        search_dto = SearchTypeSenseLocationsRequest.model_validate({"filters": filters})

        result = SearchTypesenseLocations(request_dto=search_dto).run()

        for loc in result.data:
            loc.pop("highlights", None)

        main_location = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= 0.7) else None

        suggestions = [l for l in result.data if l.get("confidence_score", 0) >= 0.4] if not main_location else []

        return {"main_location": main_location, "suggestions": suggestions}

    async def _create_data_matching_result(self, entity_type: str, entity_sub_type: str | None, query: str,
                                           result: dict[str, Any] | None) -> None:

        matching_score = None
        state = RmsDataMatchingResultState.NOT_FOUND.value

        if result:
            matching_score = result.get('confidence_score')
            state = RmsDataMatchingResultState.MATCHED.value

        dto = {"entity_type": entity_type,
               "query": str(query),
               "result": result,
               "matching_score": matching_score,
               "entity_sub_type": entity_sub_type,
               "state": state}

        request_dto = RmsDataMatchingResultCreate.model_validate(dto)
        CreateRmsDataMatchingResult.delay(request_dto.to_dict())

    def _validate_transportation_mode(self, row: dict[str, Any], key: str):
        mode = (row.get(key) or {}).get("user_input", None)

        if not mode:
            self._add_row_error(row, key, "Transportation mode is required.", suggestions=None)
            row[key] = {"user_input": mode}
            return

        possible_modes = [e.value for e in SeaFclFreightRateTransportationMode]

        if mode not in possible_modes:
            mode = FuzzyMatcher(possible_modes).get_best_match(mode)
        if mode not in possible_modes:
            self._add_row_error(row, key, f"Invalid transportation mode {(row.get(key) or {}).get("user_input", {})}",
                                suggestions=None)
        else:
            row[key] = {"user_input": mode}
        row[key] = row[key]
        return row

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

    async def set_mandatory_service_charge_codes(self):
        command = GetMandatoryServiceChargeCodes(db_session=self.db_session)
        self.mandatory_service_charge_codes = await command.execute()

    @staticmethod
    def _set_rate_source_type(data, mandatory_codes):
        rate_source_data = data.get("source")

        if not rate_source_data:
            data['source'] = {}
            data['source']['rate_source_type'] = {'user_input': None}

        if not data['source'].get('rate_source_type'):
            data['source']['rate_source_type'] = {}

        query = (data.get('source').get('rate_source_type') or {}).get('user_input')

        values = list(SeaFclFreightRateServiceRateSourceType._value2member_map_)

        if query not in values:
            rate_source_type = FuzzyMatcher(values).get_best_match(query)
        else:
            rate_source_type = query

        if rate_source_type in values:
            data["source"]['rate_source_type']['user_input'] = rate_source_type
        else:
            line_items = data.get("line_items")
            is_manual_source = False
            for charge, val in line_items.items():
                keys = val.keys()
                if charge in mandatory_codes and ('currency' in keys) or ('value' in keys):
                    is_manual_source = True
                    break

            data["source"]['rate_source_type'][
                'user_input'] = SeaFclFreightRateServiceRateSourceType.MANUAL_INPUT.value if is_manual_source else SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value

    def validate_included_line_items(self, row, item) -> None:
        value = item.get('value') or {}
        value_input = value.get('user_input')

        if value_input:
            value_input = self._add_nested_data_error(row, item.get('value') or {},
                                                      "Already included in freight, value must be empty.",
                                                      suggestions=None)
            item['value'] = value_input

        currency = item.get('value') or {}
        currency_input = currency.get('user_input')

        if currency_input:
            currency = self._add_nested_data_error(row, item.get('currency') or {},
                                                   "Already included in freight, currency must be empty.",
                                                   suggestions=None)
            item['currency'] = currency

    async def validate_mandatory_line_items(self, row, item) -> None:
        if not (item.get('unit') or {}).get('user_input'):
            unit = self._add_nested_data_error(row, {}, "unit is required.", suggestions=None)
            unit['user_input'] = None
            item['unit'] = unit

        if (item.get('currency') or {}).get('id'):
            pass
        elif not (item.get('currency') or {}).get('user_input'):
            currency = self._add_nested_data_error(row, {}, "currency is required.", suggestions=None)
            currency['user_input'] = None
            item['currency'] = currency
        else:
            currency = self._get_currency_value(str((item.get('currency') or {}).get('user_input')))

            if currency["main_currency"]:
                item["currency"] = currency["main_currency"]
            else:
                currency = self._add_nested_data_error(row, item["currency"], message="Invalid currency.",
                                                       suggestions=currency["suggestions"])

                item['currency'] = currency

        value = (item.get("value") or {}).get("user_input")

        if value:
            if not get_int_value(value):
                value = self._add_nested_data_error(row, data=item.get("value"),
                                                    message="Amount must be a Number.",
                                                    suggestions=currency["suggestions"])
                value['user_input'] = None
                item['value'] = value

        else:
            value = self._add_nested_data_error(row, data={},
                                                message="Amount is required",
                                                suggestions=currency["suggestions"])
            value['user_input'] = value

            item['value'] = value

    @staticmethod
    def _get_currency_value(value: str) -> dict[str, Any]:
        dto = SearchTypeSenseCurrenciesRequest.model_validate({"filters": {"search_query": str(value)}})

        result = SearchTypesenseCurrencies(request_dto=dto).run()

        for c in result.data:
            c.pop("highlights", None)

        main = result.data[0] if (result.data and result.data[0].get("confidence_score", 0) >= 0.2) else None

        suggestions = [c for c in result.data if not main and c.get("confidence_score", 0) >= 0.1]

        return {"main_currency": main, "suggestions": suggestions}

    def _add_row_error(self, row: dict[str, Any], field: str, message: str, suggestions: list | None) -> None:
        data = row.get(field) or {}

        data['error_message'] = message
        row[field] = data
        row['suggestions'] = {"values": suggestions}
        row['is_valid'] = False
        self.errors_count += 1

    def _add_nested_data_error(self, row, data: dict[str, Any], message: str, suggestions: list | None) -> dict[
        str, Any]:
        data['error_message'] = message
        row['is_valid'] = False
        data['suggestions'] = {"values": suggestions}
        self.errors_count += 1
        return data
