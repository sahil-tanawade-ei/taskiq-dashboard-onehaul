from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import (
    LocationFacilityType,
    LocationType,
    TypesenseLocationPreset, LocationCustomFilter,
)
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
    RmsDataMatchingResultEntityType,
    RmsDataMatchingResultState,
    SeaFclFreightRateFreeDaysType,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceRateSourceType,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis, TripType,
)
from app.core.request_context import get_context_headers
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.schemas.list_tenant_commodities import ListTenantCommoditiesRequestDto
from app.services.containers.commands.list_tenant_containers import ListTenantContainers
from app.services.containers.schemas.list_tenant_containers import ListTenantContainersRequestDto
from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.operators.schemas.list_tenant_operators import ListTenantOperatorsRequestDto
from app.services.rms.schemas.rms_data_matching_result_schema import RmsDataMatchingResultCreate
from app.utils.fuzzy_matcher import FuzzyMatcher
from app.utils.json_helper import get_int_value


class ValidateRmsCsv2:
    def __init__(self, db_session=AsyncSession, mandatory_service_charge_codes: dict[str, Any] = None):
        self.db_session = db_session
        self.mandatory_service_charge_codes = mandatory_service_charge_codes

    async def _validate_row(self, row: dict[str, Any]) -> dict[str, Any]:
        self.errors_count = 0
        self.set_added_services(row)
        self.set_disabled_services(row)
        self.set_haulage_services_leg(row)

        self.total_auto_detections_count = 0

        self._validate_movement_type(row)
        self._validate_validity_basis(row)
        await self._validate_free_days(row, "origin_free_days")
        await self._validate_free_days(row, "destination_free_days")

        await self._validate_origin_location(row)

        await self._validate_destination_location(row)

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

        await self._validate_movement_via_location(row)
        self._validate_trip_type(row)
        await self._validate_storage_free_days(row, "origin")
        await self._validate_storage_free_days(row, "destination")

        row["added_services"] = list(set(self.added_services))
        row["disabled_services"] = list(set(self.disabled_services))
        row['errors_count'] = self.errors_count
        row['total_auto_detections_count'] = self.total_auto_detections_count

        return row

    def _validate_movement_type(self, row: dict[str, Any]) -> None:
        movement_type_data = row.get("movement_type")

        if not movement_type_data:
            row["movement_type"] = {"user_input": None}

        movement_type_input = str(row["movement_type"].get("user_input"))

        movement_type_input = self.clean_user_input(movement_type_input)

        values = list(SeaFclFreightRateMovementType._value2member_map_)

        movement_type = movement_type_input

        if movement_type not in values:
            movement_type = FuzzyMatcher(values).get_best_match(movement_type)

        if movement_type in values:
            row["movement_type"] = {"user_input": movement_type}
        else:
            self._add_row_error(row=row, key='movement_type', value=movement_type_input,
                                message=f"Invalid movement type: {movement_type}",
                                suggestions=values)

    def _validate_validity_basis(self, row):
        validity_basis_data = row.get("validity_basis")

        if not validity_basis_data:
            validity_basis_data = {"user_input": None}
            row["validity_basis"] = validity_basis_data

        if str(row["validity_basis"].get('one_assist') or "").lower() == "true":
            return

        validity_basis_input = self.clean_user_input(validity_basis_data.get("user_input"))

        values = list(SeaFclFreightRateValidityBasis._value2member_map_)
        validity_basis = validity_basis_input
        if validity_basis not in values:
            validity_basis = FuzzyMatcher(values).get_best_match(validity_basis)

        if validity_basis in values:
            row["validity_basis"] = {"user_input": validity_basis}
        else:
            self._add_row_error(row=row, key='validity_basis', value=validity_basis_input,
                                message=f"Invalid validity basis: {validity_basis}", suggestions=values)

    async def _validate_free_days(self, row: dict[str, Any], key: str) -> None:
        free_days = row[key] or {}

        if not free_days:
            free_days = {"type": {"user_input": None}}
            row[key] = free_days

        free_day_type_data = row[key].get("type")

        if not free_day_type_data:
            free_day_type_data = {"user_input": None}
            row[key]["type"] = free_day_type_data

        user_input = row[key].get("type").get("user_input")

        user_input = self.clean_user_input(user_input)

        possible_types = list(SeaFclFreightRateFreeDaysType._value2member_map_)

        if user_input not in possible_types:
            user_input = FuzzyMatcher(possible_types).get_best_match(user_input)


        if user_input not in possible_types:
            free_day_type = self._add_nested_data_error(data={}, value=user_input,
                                                        message="Invalid free days type",
                                                        suggestions=possible_types)
            row[key]['type'] = free_day_type
            return

        if user_input == SeaFclFreightRateFreeDaysType.COMBINED.value:
            free_days = {
                "type": {"user_input": SeaFclFreightRateFreeDaysType.COMBINED.value},
                "total_free_days": free_days.get('total_free_days'),
            }

        if user_input == SeaFclFreightRateFreeDaysType.SPLIT.value:
            detention_free_days_data = free_days.get('detention_free_days') or {}
            detention_free_days = detention_free_days_data.get('user_input')

            if not detention_free_days:
                self._add_nested_data_error(data=detention_free_days_data, value=None,
                                            message="Detention free days is required for split free days type.",
                                            suggestions=None)

            demurrage_free_days_data = free_days.get("demurrage_free_days") or {}
            demurrage_free_days = demurrage_free_days_data.get("user_input")

            if not demurrage_free_days:
                self._add_nested_data_error(data=demurrage_free_days_data, value=None,
                                            message="demurrage free days is required for split free days type.",
                                            suggestions=None)
            free_days = {
                "type": {"user_input": SeaFclFreightRateFreeDaysType.SPLIT.value},
                "total_free_days": {"user_input": None},
            }

            free_days['demurrage_free_days'] = demurrage_free_days_data
            free_days['detention_free_days'] = detention_free_days_data

        row[key] = free_days


    def set_added_services(self, row: dict[str, Any]) -> None:
        added_services = row.get("added_services")

        self.added_services = added_services

    def set_disabled_services(self, row: dict[str, Any]) -> None:
        disabled_services = row.get("disabled_services") or []

        haulage_services = [
            f'origin-{ServiceType.HAULAGE_FREIGHT.value}-l1',
            f'origin-{ServiceType.HAULAGE_FREIGHT.value}-l2',
            f'destination-{ServiceType.HAULAGE_FREIGHT.value}-l1',
            f'destination-{ServiceType.HAULAGE_FREIGHT.value}-l2'
        ]

        for service in self.added_services:
            if service in haulage_services:
                disabled_services.append(service)

        self.disabled_services = disabled_services

    async def _validate_destination_location(self, row) -> None:
        location_filters_mappings = {
            "destination_location1": {
                "custom_filter": LocationCustomFilter.BULK_LOCATION1.value,
            },
            "destination_location2": {
                "facility_type": LocationFacilityType.ICD.value,
            },
            "destination_location3": {
                "facility_type": LocationFacilityType.SEAPORT.value
            },
        }

        user_input_mappings = {
            "destination_location1": None,
            "destination_location2": None,
            "destination_location3": None,
        }

        for key, location_filter in location_filters_mappings.items():
            location_input_data = row.get(key) or {}
            if location_input_data.get('id') or location_input_data.get('is_auto_detected'):
                location_data = self._clean_error_keys_data(location_input_data)
                row[key] = location_data
                user_input_mappings[key] = location_data
                continue

            val = (row.get(key) or {}).get('user_input')

            val = self.clean_user_input(val)
            user_input_mappings[key] = val

            if not val or (row.get(key) or {}).get('is_auto_detected') or (row.get(key) or {}).get('id'):
                continue

            filters = {
                "search_query": str(val),
                "typesense_preset": TypesenseLocationPreset.LOCATION_VALIDATION
            }

            filters.update(location_filter)

            loc = self._search_location(filters)
            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                    entity_sub_type=key, query=val,
                                                    result=loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True
                self.total_auto_detections_count += 1
                country_ids = self._get_location_country_ids(row, location_type='origin')

                country_id = loc["main_location"].get('country_id')

                if country_id in country_ids:
                    self._add_row_error(row=row, key=key, value=None,
                                        message="Destination port country should be different from origin country.",
                                        suggestions=None)
                row[key] = loc["main_location"]

            if not loc["main_location"]:
                row[key] = row.get(key)
                self._add_row_error(row=row, key=key, value=val, message=f"location {val} is not found",
                                    suggestions=loc["suggestions"])

        if not user_input_mappings['destination_location3']:
            self._add_row_error(row=row, key='destination_location3', value=None, message="Seaport name is required",
                                suggestions=None)
            user_input_mappings['destination_location3'] = row['destination_location3']

        destination_transportation_mode1 = row.get("destination_transportation_mode1")
        destination_transportation_mode2 = row.get("destination_transportation_mode2")
        # 1
        if user_input_mappings['destination_location1'] and user_input_mappings['destination_location2'] and \
                user_input_mappings['destination_location3']:
            self._validate_transportation_mode(
                row, "destination_transportation_mode1",
            )

            self._validate_transportation_mode(
                row, "destination_transportation_mode2",
            )
            return

        # 2
        if not user_input_mappings['destination_location1'] and user_input_mappings['destination_location2'] and \
                user_input_mappings['destination_location3']:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row=row, key='destination_transportation_mode2', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        # 3
        if user_input_mappings['destination_location1'] and not user_input_mappings['destination_location2'] and \
                user_input_mappings['destination_location3']:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None

            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row=row, key='destination_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        if not user_input_mappings['destination_location1'] and not user_input_mappings['destination_location2'] and \
                user_input_mappings['destination_location3']:
            row['destination_transportation_mode1'] = None
            row['destination_transportation_mode2'] = None
            return

        # 4

        # 5
        if user_input_mappings['destination_location1'] and not user_input_mappings['destination_location2'] and \
                user_input_mappings['destination_location3']:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None

            elif not destination_transportation_mode1 and not destination_transportation_mode2:
                self._add_row_error(row=row, key='destination_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        # 6
        if user_input_mappings['destination_location1'] and not user_input_mappings['destination_location2'] and not \
                user_input_mappings['destination_location3']:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None

            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif not destination_transportation_mode2 and not destination_transportation_mode1:
                self._add_row_error(row=row, key='destination_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return
        # 7
        if not user_input_mappings['destination_location1'] and user_input_mappings['destination_location2'] and not \
                user_input_mappings['destination_location3']:
            if destination_transportation_mode1:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode1",
                )
                row['destination_transportation_mode2'] = None
            elif destination_transportation_mode2:
                self._validate_transportation_mode(
                    row, "destination_transportation_mode2",
                )
                row['destination_transportation_mode1'] = None
            elif not destination_transportation_mode2 and not destination_transportation_mode1:
                self._add_row_error(row=row, key='destination_transportation_mode2', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

    async def _validate_origin_location(self, row) -> None:
        location_filters_mappings = {
            "origin_location1": {
                "custom_filter": LocationCustomFilter.BULK_LOCATION1.value,
            },
            "origin_location2": {
                "facility_type": LocationFacilityType.ICD.value,
            },
            "origin_location3": {
                "facility_type": LocationFacilityType.SEAPORT.value
            },
        }

        user_input_mappings = {
            "origin_location1": None,
            "origin_location2": None,
            "origin_location3": None,
        }
        for key, location_filters in location_filters_mappings.items():
            location_input_data = row.get(key) or {}

            if location_input_data.get('id') or location_input_data.get('is_auto_detected'):
                location_data = self._clean_error_keys_data(location_input_data)
                row[key] = location_data
                user_input_mappings[key] = location_data
                continue

            val = (row.get(key) or {}).get('user_input')

            val = self.clean_user_input(val)

            user_input_mappings[key] = val

            if not val or (row.get(key) or {}).get('is_auto_detected') or (row.get(key) or {}).get('id'):
                continue

            filters = {
                "search_query": str(val),
                "typesense_preset": TypesenseLocationPreset.LOCATION_VALIDATION
            }
            filters.update(location_filters)

            loc = self._search_location(filters)

            await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                    entity_sub_type=key, query=val,
                                                    result=loc["main_location"])

            if loc["main_location"]:
                loc["main_location"]['is_auto_detected'] = True
                self.total_auto_detections_count += 1
                row[key] = loc["main_location"]

            if not loc["main_location"]:
                self._add_row_error(row=row, key=key, value=val, message=f"location {val} is not found",
                                    suggestions=loc["suggestions"])
                row[key] = row[key]

        if not user_input_mappings['origin_location3']:
            self._add_row_error(row=row, key='origin_location3', value=None, message="Seaport name is required",
                                suggestions=None)
            user_input_mappings['origin_location3'] = row['origin_location3']

        origin_transportation_mode1 = row.get("origin_transportation_mode1")
        origin_transportation_mode2 = row.get("origin_transportation_mode2")
        # 1

        if user_input_mappings['origin_location1'] and user_input_mappings['origin_location2'] and user_input_mappings[
            'origin_location3']:
            self._validate_transportation_mode(
                row, "origin_transportation_mode1",
            )

            self._validate_transportation_mode(
                row, "origin_transportation_mode2",
            )
            return

        # 2
        if not user_input_mappings['origin_location1'] and user_input_mappings['origin_location2'] and \
                user_input_mappings['origin_location3']:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif not origin_transportation_mode1 and not origin_transportation_mode2:
                self._add_row_error(row=row, key='origin_transportation_mode2', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        # 3
        if user_input_mappings['origin_location1'] and not user_input_mappings['origin_location2'] and \
                user_input_mappings['origin_location3']:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None

            elif not origin_transportation_mode1 and not origin_transportation_mode2:

                self._add_row_error(row=row, key='origin_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        if not user_input_mappings['origin_location1'] and not user_input_mappings['origin_location2'] and \
                user_input_mappings['origin_location3']:
            row['origin_transportation_mode1'] = None
            row['origin_transportation_mode2'] = None
            return

        # 4

        # 5
        if user_input_mappings['origin_location1'] and not user_input_mappings['origin_location2'] and \
                user_input_mappings['origin_location3']:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None

            elif not origin_transportation_mode1 and not origin_transportation_mode2:
                self._add_row_error(row=row, key='origin_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

        # 6
        if user_input_mappings['origin_location1'] and not user_input_mappings['origin_location2'] and not \
                user_input_mappings['origin_location3']:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None

            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif not origin_transportation_mode2 and not origin_transportation_mode1:
                self._add_row_error(row=row, key='origin_transportation_mode1', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return
        # 7
        if not user_input_mappings['origin_location1'] and user_input_mappings['origin_location2'] and not \
                user_input_mappings['origin_location3']:
            if origin_transportation_mode1:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode1",
                )
                row['origin_transportation_mode2'] = None
            elif origin_transportation_mode2:
                self._validate_transportation_mode(
                    row, "origin_transportation_mode2",
                )
                row['origin_transportation_mode1'] = None
            elif not origin_transportation_mode2 and not origin_transportation_mode1:
                self._add_row_error(row=row, key='origin_transportation_mode2', value=None,
                                    message="Transportation mode is required.",
                                    suggestions=None)
            return

    async def _validate_movement_via_location(self, row: dict[str, Any]) -> None:
        key = "movement_via_location"

        val = row.get(key)

        if not val:
            row[key] = {'user_input': None}

        if row[key].get('id') or row[key].get('is_auto_detected'):
            location_data = self._clean_error_keys_data(row[key])
            row[key] = location_data
            return

        val = row[key].get('user_input')

        val = self.clean_user_input(val)

        movement_type = (row.get("movement_type") or {}).get('user_input')

        if not val:
            if movement_type == SeaFclFreightRateMovementType.TRANS.value:
                self._add_row_error(row=row, key=key, value=val,
                                    message="Movement via ports is required in case of trans shipment.",
                                    suggestions=None)
            return

        if movement_type == SeaFclFreightRateMovementType.DIRECT.value and val:
            row[key] = {'user_input': None}
            return

        filters = {
            "search_query": str(val),
            "type": LocationType.FACILITY.value,
            "facility_type": [LocationFacilityType.SEAPORT.value],
            "typesense_preset": TypesenseLocationPreset.LOCATION_VALIDATION,
            "omit_cluster_locations": True
        }

        loc = self._search_location(filters)

        await self._create_data_matching_result(entity_type=RmsDataMatchingResultEntityType.LOCATION.value,
                                                entity_sub_type=LocationFacilityType.SEAPORT.value, query=val,
                                                result=loc["main_location"])

        if loc["main_location"]:
            country_ids = self._get_location_country_ids(row, location_type=None)
            country_id = int(loc["main_location"].get('country_id'))

            row[key] = loc["main_location"]

            if country_id in country_ids:
                self._add_row_error(row=row, key=key, value=val,
                                    message="Movement via port country should be different from origin/destination country.",
                                    suggestions=None)

        else:
            self._add_row_error(row=row, key=key, value=val, message=
            "Invalid location.", suggestions=loc["suggestions"])

    async def _validate_entity(self, row, field, search_cls, schema_cls, min_conf: float, suggest_conf: float):
        data = row.get(field) or {}

        if not data:
            data['user_input'] = None
            row[field] = data

        if data.get('one_assist') or data.get('id'):
            return

        value = data.get('user_input')

        value = self.clean_user_input(value)

        if not value:
            self._add_row_error(row=row, key=field, value=value, message=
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
            self._add_row_error(row=row, key=field, value=value, message=
            f"Invalid {field}.", suggestions=suggestions)
        else:
            main = await self.set_tenant_entity_id(field, main)
            main['is_auto_detected'] = True
            self.total_auto_detections_count += 1
            row[field] = main

    async def _validate_validities(self, row: dict[str, Any]) -> None:
        start_date_data = row.get("validity_start_date") or {}
        end_date_data = row.get("validity_end_date") or {}

        start_date_input = start_date_data.get("user_input")
        start_date_input = self.clean_user_input(start_date_input)
        start_date = None

        if start_date_input:
            start_date = FuzzyMatcher().get_valid_date(start_date_input)

            if start_date:
                row['validity_start_date'] = {"user_input": start_date}
            else:
                self._add_row_error(row=row, key='validity_start_date', value=start_date_input, message=
                "Invalid validity start date format.", suggestions=None)
        else:
            self._add_row_error(row=row, key='validity_start_date', value=None, message=
            "Validity start date is required.", suggestions=None)

        end_date_input = end_date_data.get("user_input")
        end_date = None

        if end_date_input:
            end_date = FuzzyMatcher().get_valid_date(end_date_input)
            if end_date:
                row['validity_end_date'] = {"user_input": end_date}
            else:
                self._add_row_error(row=row, key='validity_end_date', value=end_date_input, message=
                "Invalid validity end date format.", suggestions=None)
        else:
            self._add_row_error(row=row, key='validity_end_date', value=None, message=
            "Validity end date is required.", suggestions=None)

        if start_date and end_date and start_date >= end_date:
            self._add_row_error(row=row, key='validity_end_date', value=end_date, message=
            "Validity End date must be after the Validity start date.", suggestions=None)

    async def _validate_services(self, row: dict[str, Any]) -> None:

        services = self._set_added_services_default_values(row)

        if not services:
            return

        valid_services = [s.value for s in ServiceType] + [f"origin-{ServiceType.DOCUMENTS_AND_ADMIN.value}",
                                                           f'origin-{ServiceType.PORT_AND_TERMINAL.value}',
                                                           f'destination-{ServiceType.DOCUMENTS_AND_ADMIN.value}',
                                                           f'destination-{ServiceType.PORT_AND_TERMINAL.value}',
                                                           f'origin-{ServiceType.HAULAGE_FREIGHT.value}-l1',
                                                           f'origin-{ServiceType.HAULAGE_FREIGHT.value}-l2',
                                                           f'destination-{ServiceType.HAULAGE_FREIGHT.value}-l1',
                                                           f'destination-{ServiceType.HAULAGE_FREIGHT.value}-l2'
                                                           ]

        for service_name, data in services.items():
            if service_name != ServiceType.SEA_FCL_FREIGHT.value and service_name.split('-')[
                1] == ServiceType.HAULAGE_FREIGHT.value:
                charge_code_service_type = "-".join(service_name.split('-')[:2])
            else:
                charge_code_service_type = service_name

            if service_name != ServiceType.SEA_FCL_FREIGHT.value and service_name.split('-')[
                1] == ServiceType.HAULAGE_FREIGHT.value:
                self._validate_haulage_service(row, service_name)

            mandatory_code_data = self.mandatory_service_charge_codes.get(charge_code_service_type, [])

            mandatory_codes = []
            if mandatory_code_data:
                mandatory_codes = [code_item.get('mandatory_codes') for code_item in mandatory_code_data]

            if service_name != ServiceType.SEA_FCL_FREIGHT.value:
                self._set_rate_source_type(data, mandatory_codes)

            if service_name not in valid_services:
                self._add_nested_data_error(data=data, value=service_name, message=f"Invalid service '{service_name}'",
                                            suggestions=valid_services)

                continue
            rate_source_type = None

            for code, item in (data.get("line_items") or {}).items():
                rate_source_type = (data.get('source', {}).get('rate_source_type') or {}).get('user_input')

                is_value = item.get('value', {}).get('user_input')
                if not is_value and code not in mandatory_codes:
                    self.clean_included_line_items(item)
                    continue

                if service_name != ServiceType.SEA_FCL_FREIGHT.value and rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value:
                    data['payment_term'] = {'user_input': None}
                    self.clean_included_line_items(item)
                else:
                    await self.validate_mandatory_line_items(item)

            if rate_source_type and rate_source_type != SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value:
                payment_term_data = data.get("payment_term")

                if not payment_term_data:
                    payment_term_data = {"user_input": None}

                payment_term_input = payment_term_data.get('user_input')

                payment_term_input = self.clean_user_input(payment_term_input)

                valid_terms = [t.value for t in SeaFclFreightRateServicePaymentTerm]

                if not payment_term_input:
                    terms = self._add_nested_data_error({}, value=None,
                                                        message="payment term is required",
                                                        suggestions=valid_terms)
                    data['payment_term'] = terms

                elif payment_term_input not in valid_terms:
                    terms = self._add_nested_data_error(data=data['payment_term'], value=payment_term_input,
                                                        message="invalid payment term",
                                                        suggestions=valid_terms)
                    data['payment_term'] = terms
                else:
                    data['payment_term'] = {'user_input': payment_term_input}
        row['services'] = services

    @staticmethod
    def _search_location(filters) -> dict[str, Any]:
        search_dto = SearchTypeSenseLocationsRequest.model_validate({"filters": filters})

        context_headers = get_context_headers()

        tenant_entity_ids = int(context_headers.get("tenant_entity_id"))
        search_dto.filters.tenant_entity_ids = [tenant_entity_ids]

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
        # CreateRmsDataMatchingResult.delay(request_dto.to_dict())

    def _validate_transportation_mode(self, row: dict[str, Any], key: str):
        mode_data = row.get(key)

        if not mode_data:
            mode_data = {"user_input": None}
            row[key] = mode_data

        mode_input = row[key].get("user_input")

        mode_input = self.clean_user_input(mode_input)

        if not mode_input:
            self._add_row_error(row=row, key=key, value=None, message="Transportation mode is required.",
                                suggestions=None)
            return None

        possible_modes = [e.value for e in SeaFclFreightRateTransportationMode]

        mode = mode_input

        if mode_input not in possible_modes:
            mode = FuzzyMatcher(possible_modes).get_best_match(mode)

        if mode not in possible_modes:
            self._add_row_error(row=row, key=key, value=mode_input,
                                message=f"Invalid transportation mode {(row.get(key) or {}).get("user_input", {})}",
                                suggestions=None)
        else:
            row[key] = {"user_input": mode}
        row[key] = row[key]
        return row

    @staticmethod
    def _get_location_country_ids(row, location_type: str | None) -> set[int]:
        origin_location_keys = ['origin_location1', 'origin_location2', 'origin_location3']
        destination_location_keys = ['destination_location1', 'destination_location2', 'destination_location3']

        if location_type == 'origin':
            location_keys = origin_location_keys
        elif location_type == 'destination':
            location_keys = destination_location_keys
        else:
            location_keys = origin_location_keys + destination_location_keys

        country_ids = set()

        for key in location_keys:
            location = row.get(key)
            if location and isinstance(location, dict):
                country_id = location.get('country_id')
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

    def _set_rate_source_type(self, data, mandatory_codes):
        rate_source_data = data.get("source")

        if not rate_source_data:
            data['source'] = {}
            data['source']['rate_source_type'] = {'user_input': None}

        if not data['source'].get('rate_source_type'):
            data['source']['rate_source_type'] = {}

        query_input = data.get('source').get('rate_source_type').get('user_input')
        query = self.clean_user_input(query_input)

        values = list(SeaFclFreightRateServiceRateSourceType._value2member_map_)

        if query:
            rate_source_type = FuzzyMatcher(values).get_best_match(query)
            if rate_source_type:
                if rate_source_type in values:
                    data["source"]['rate_source_type']['user_input'] = rate_source_type
                    return
        else:
            line_items = data.get("line_items") or {}
            is_manual_source = False

            for charge, val in line_items.items():
                is_value = val.get('value', {}).get('user_input')

                if charge in mandatory_codes and is_value:
                    is_manual_source = True
                    break

            data["source"]['rate_source_type'][
                'user_input'] = SeaFclFreightRateServiceRateSourceType.MANUAL_INPUT.value if is_manual_source else SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value

    def clean_included_line_items(self, item) -> None:
        currency_data = {'user_input': None}

        value_data = {'user_input': None}

        unit_data = {'user_input': None}
        item['unit'] = unit_data
        item['currency'] = currency_data
        item['value'] = value_data


    async def validate_mandatory_line_items(self, item) -> None:
        unit_data = item.get('unit')

        if not unit_data:
            unit_data = {'user_input': None}
            item['unit'] = unit_data

        unit_user_input = unit_data.get('user_input')
        unit_user_input = self.clean_user_input(unit_user_input)

        if not unit_user_input:
            unit = self._add_nested_data_error(data=unit_data, value="", message="unit is required.",
                                               suggestions=None)
            item['unit'] = unit

        currency_data = item.get('currency')
        if not currency_data:
            currency_data = {'user_input': None}
            item['currency'] = currency_data

        currency_user_input = currency_data.get('user_input')

        currency_user_input = self.clean_user_input(currency_user_input)

        if item.get('currency').get('id'):
            pass
        elif not currency_user_input:
            currency = self._add_nested_data_error(data={}, value=None, message="currency is required.",
                                                   suggestions=None)

            item['currency'] = currency
        else:
            currency = self._get_currency_value(str(currency_user_input))

            if currency["main_currency"]:
                item["currency"] = currency["main_currency"]
            else:
                currency = self._add_nested_data_error(data=item["currency"], value=currency_user_input,
                                                       message="Invalid currency.",
                                                       suggestions=currency["suggestions"])

                item['currency'] = currency

        value_data = item.get("value")

        if not value_data:
            value_data = {'user_input': None}
            item['value'] = value_data

        value_user_input = item.get("value").get('user_input')

        value_user_input = self.clean_user_input(value_user_input)

        if value_user_input:
            if not get_int_value(value_user_input):
                value = self._add_nested_data_error(data=item.get("value"), value=value_user_input,
                                                    message="Amount must be a Number.",
                                                    suggestions=None)
                item['value'] = value

        else:
            value = self._add_nested_data_error(data={}, value=None,
                                                message="Amount is required",
                                                suggestions=None)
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

    def _add_row_error(self, row: dict[str, Any], key: str, value: str | None, message: str,
                       suggestions: list | None) -> None:
        data = row.get(key) or {}
        data['user_input'] = value
        data['suggestions'] = {"values": suggestions}
        data['error_message'] = message
        row[key] = data
        self.errors_count += 1

    def _add_nested_data_error(self, data: dict[str, Any], value: str | None, message: str, suggestions: list | None) -> \
            dict[
                str, Any]:
        data['error_message'] = message
        data['user_input'] = value
        data['suggestions'] = {"values": suggestions}
        self.errors_count += 1
        return data

    @staticmethod
    def clean_user_input(value):
        if value:
            value = str(value)

            if value.lower() in ("null", "nil", "none", ""):
                return None
            else:
                return value.strip().lower()

        return None

    @staticmethod
    def _clean_error_keys_data(location_input_data) -> dict[str, Any]:
        transient_keys = {"error_message", "user_input"}

        for key in transient_keys:
            if key in location_input_data:
                location_input_data.pop(key)
        return location_input_data

    def _set_added_services_default_values(self, row) -> None:
        services = row.get("services")
        added_services = row.get("added_services")
        mandatory_codes = self.mandatory_service_charge_codes

        for added_service in added_services:
            if added_service not in services or not services[added_service].get('line_items'):
                services.setdefault(added_service, {"line_items": {}})
                line_items = {}
                service_mandatory_codes = mandatory_codes.get(added_service, [])
                if service_mandatory_codes:
                    for code_data in service_mandatory_codes:
                        line_items[code_data.get('mandatory_codes')] = {
                            'unit': {'user_input': code_data.get('default_unit')}}

                    services[added_service]["line_items"] = line_items

        return services

    def set_haulage_services_leg(self, row: dict):
        for applicability in [ChargeCodeApplicability.ORIGIN.value, ChargeCodeApplicability.DESTINATION.value]:
            for leg in ['1', '2']:
                location_key = f"{applicability}_location{leg}"
                location = row.get(location_key) or {}

                if location.get("user_input") or location.get("id"):
                    self.added_services.append(f"{applicability}-{ServiceType.HAULAGE_FREIGHT.value}-l{leg}")
                    self.disabled_services.append(f"{applicability}-{ServiceType.HAULAGE_FREIGHT.value}-l{leg}")

    def _validate_haulage_service(self, row: dict, service_name):
        if service_name not in self.added_services:
            return
        keys = service_name.split('-')
        leg = keys[2]
        location_number = leg[-1]
        location_key = f"{keys[0]}_location{location_number}"
        location = row.get(location_key)

        if location and (location.get('id') or location.get('user_input')):
            return

        self._add_row_error(row=row, key=location_key, value=None,
                            message="Location is required for Haulage Freight service.",
                            suggestions=None)

    def _validate_trip_type(self, row):
        for applicability in [ChargeCodeApplicability.ORIGIN.value, ChargeCodeApplicability.DESTINATION.value]:
            location_leg_mappings = {
                'city/zone': 1,
                'ICD/ramp': 2
            }

            for leg_type, leg in location_leg_mappings.items():
                trip_type_key = f"{applicability}_trip_type_mode{leg}"
                trip_type_input = (row.get(trip_type_key) or {}).get("user_input") or ""
                transportation_mode = (row.get(f"{applicability}_transportation_mode{leg}") or {}).get("user_input")

                if transportation_mode == SeaFclFreightRateTransportationMode.TRAILER.value:

                    if not trip_type_input:
                        self._add_row_error(row=row, key=trip_type_key, value=None,
                                            message=f"Trip type is required for {applicability} {leg_type} Trailer transportation mode.",
                                            suggestions=None)
                        continue

                    trip_type = self.clean_user_input(trip_type_input)
                    values = list(TripType._value2member_map_)

                    if trip_type not in values:
                        trip_type = FuzzyMatcher(values).get_best_match(trip_type)

                    if trip_type in values:
                        row[trip_type_key] = {"user_input": trip_type}
                    else:
                        self._add_row_error(row=row, key=trip_type_key, value=trip_type_input,
                                            message=f"Trip type is invalid for {applicability} {leg_type} Trailer transportation mode.",
                                            suggestions=None)
                else:
                    if trip_type_input:
                        row[trip_type_key] = {"user_input": None}
                        continue

    async def _validate_storage_free_days(self, row, applicability: str) -> None:
        free_days_data = row.get(f"{applicability}_storage_free_days") or {}

        total_free_days_input = free_days_data.get("total_free_days", {}).get("user_input")

        are_free_days_required = ((row.get(f"{applicability}_location1") or {}).get("user_input") or
                                  (row.get(f"{applicability}_location1") or {}).get("id") or
                                  (row.get(f"{applicability}_location2") or {}).get("id") or
                                  (row.get(f"{applicability}_location2") or {}).get("id")
                                  )

        validated_free_days_data = {
            "type": {"user_input": None},
            "total_free_days": {"user_input": None}
        }

        if are_free_days_required:
            validated_free_days_data['type'] = { "user_input": SeaFclFreightRateFreeDaysType.COMBINED.value }

            if total_free_days_input and not isinstance(total_free_days_input, int):
                self._add_nested_data_error(data = validated_free_days_data.get('total_free_days'), value = total_free_days_input, message="Total free days must be a number.", suggestions=None)

            elif not total_free_days_input:
                self._add_nested_data_error(data = validated_free_days_data.get('total_free_days'), value = total_free_days_input, message="Total free days is required.", suggestions=None)

            else:
                validated_free_days_data['total_free_days'] = { "user_input": total_free_days_input }
        else:
            validated_free_days_data = {
                "type": {"user_input": None},
                "total_free_days": {"user_input": None}
            }
        row[f"{applicability}_storage_free_days"] = validated_free_days_data

    def validate_included_line_items(self, item) -> None:
        value_data = item.get('value')

        if not value_data:
            value_data = {'user_input': None}
            item['value'] = value_data

        value_input = value_data.get('user_input')

        value_input = self.clean_user_input(value_input)

        if value_input:
            value_input = self._add_nested_data_error(data=item.get('value'), value=value_input, message=
            "Already included in freight, value must be empty.",
                                                      suggestions=None)
            item['value'] = value_input

        currency_data = item.get('currency')

        if not currency_data:
            currency_data = {'user_input': None}
            item['currency'] = currency_data

        currency_input = currency_data.get('user_input')

        currency_input = self.clean_user_input(currency_input)

        if currency_input:
            currency = self._add_nested_data_error(data=item.get('currency'), value=currency_input,
                                                   message="Already included in freight, currency must be empty.",
                                                   suggestions=None)
            item['currency'] = currency

        unit_data = item.get('unit')

        if not unit_data:
            unit_data = {'user_input': None}
            item['unit'] = unit_data

        unit_user_input = unit_data.get('user_input')
        unit_user_input = self.clean_user_input(unit_user_input)

        if not unit_user_input:
            unit = self._add_nested_data_error(data=unit_data, value="", message="unit is required.",
                                               suggestions=None)
            item['unit'] = unit
