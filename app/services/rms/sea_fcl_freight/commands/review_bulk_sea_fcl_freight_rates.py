from typing import Any

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType, TradeType
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import (
    RateDetailSessionSessionType,
    RateDetailSessionState,
    RateProcessingRedisKeys,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceRateSourceType, SeaFclFreightRateTransportationMode,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.helper.rms_redis_helper import RmsRedisHelper
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail_session import (
    CreateRateDetailSessionRequest,
    CreateRateDetailSessionResponse,
)
from app.services.rms.schemas.rate_detail_session import (
    RateCsvProcessingCount,
    RateDetailSessionStats,
)
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.commands.bulk_create_sea_fcl_freight_rate import (
    BulkCreateSeaFclFreightRate,
)
from app.services.rms.sea_fcl_freight.schemas.bulk_create_sea_fcl_freight_rate import (
    BulkCreateSeaFclFreightRateRequest,
    BulkSeaFclFreightRateAttributes,
    BulkSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import (
    RequestSeaFclFreightRateServiceCharge,
)
from app.services.rms.sea_fcl_freight.schemas.review_bulk_sea_fcl_freight_rates import (
    ReviewBulkSeaFclFreightRatesRequest,
    ReviewBulkSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


# sample = https://cdn.onehaul.dev/uploads/fe82971ec615c254a45f38192768cb19/raw_rates-1rate.csv
# after validation = https://cdn.onehaul.dev/uploads/b9ef301536c1950e5c9a05abea22643f/bulk-sea-fcl-freight-rates-validated-212.csv

class ReviewBulkSeaFclFreightRates(AsyncBaseCommand):
    SERVICE_DEFINITIONS = {
        "sea_fcl_freight": {
            "service_type": ServiceType.SEA_FCL_FREIGHT,
            "applicability": SeaFclFreightRateServiceApplicableAt.BOTH.value,
        },
        "origin-port_and_terminal": {
            "service_type": ServiceType.PORT_AND_TERMINAL,
            "applicability": SeaFclFreightRateServiceApplicableAt.ORIGIN.value,
        },
        "destination-port_and_terminal": {
            "service_type": ServiceType.PORT_AND_TERMINAL,
            "applicability": SeaFclFreightRateServiceApplicableAt.DESTINATION.value,
        },
        "origin-document_and_admin": {
            "service_type": ServiceType.DOCUMENTS_AND_ADMIN,
            "applicability": SeaFclFreightRateServiceApplicableAt.ORIGIN.value,
        },
        "destination-document_and_admin": {
            "service_type": ServiceType.DOCUMENTS_AND_ADMIN,
            "applicability": SeaFclFreightRateServiceApplicableAt.DESTINATION.value,
        },
        "origin-haulage_fcl_freight-l1": {
            "service_type": ServiceType.HAULAGE_FREIGHT,
            "applicability": SeaFclFreightRateServiceApplicableAt.ORIGIN.value,
            "transportation_leg": 1,
            "transportation_mode": "origin_transportation_mode1",
        },
        "destination-haulage_fcl_freight-l1": {
            "service_type": ServiceType.HAULAGE_FREIGHT,
            "applicability": SeaFclFreightRateServiceApplicableAt.DESTINATION.value,
            "transportation_leg": 1,
            "transportation_mode": "destination_transportation_mode1",
        },
        "origin-haulage_fcl_freight-l2": {
            "service_type": ServiceType.HAULAGE_FREIGHT,
            "applicability": SeaFclFreightRateServiceApplicableAt.ORIGIN.value,
            "transportation_leg": 2,
            "transportation_mode": "origin_transportation_mode2",
        },
        "destination-haulage_fcl_freight-l2": {
            "service_type": ServiceType.HAULAGE_FREIGHT,
            "applicability": SeaFclFreightRateServiceApplicableAt.DESTINATION.value,
            "transportation_leg": 2,
            "transportation_mode": "destination_transportation_mode2",
        },

    }

    def __init__(self, request_dto: ReviewBulkSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.rms_redis_helper = RmsRedisHelper(rate_detail_id=self.request_dto.rate_detail_id,
                                               key=RateProcessingRedisKeys.RATES_PROCESSING_COUNT.value)

    async def execute(self) -> ReviewBulkSeaFclFreightRatesResponse:
        rate_detail = await self.rate_detail_repo.find_by_id(self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        csv_manager = CSVManager()
        read_file = ReadFile(self.request_dto.csv_url)

        data = read_file.read_csv()
        total_records = len(data)

        df = pd.DataFrame()
        all_csv_row_rate_id_mappings = {}

        file_data = read_file.read_csv_in_batches(chunksize=5)
        processed_records = 0
        added_rates_count = 0

        for chunk in file_data:
            prepared_rows = []
            batch_rows = []
            for row in chunk.to_dict('records'):
                processed_records += 1
                row = deep_parse_json(row)
                batch_rows.append(row)

                if int(row.get("errors_count")) == 0:
                    prepared_rows.append(self._remove_empty_fields(row))

            if batch_rows:
                df = pd.concat([df, pd.DataFrame(batch_rows)], ignore_index=True)

            if prepared_rows:
                response = await self._create_sea_fcl_freight_rates(prepared_rows)
                if hasattr(response, 'csv_row_rate_id_mappings') and response.csv_row_rate_id_mappings:
                    added_rates_count += len(response.csv_row_rate_id_mappings)
                    all_csv_row_rate_id_mappings.update(response.csv_row_rate_id_mappings)

            await self.set_redis_counts(total_records, processed_records, added_rates_count)

        df_csv_url = None

        if not df.empty and all_csv_row_rate_id_mappings:
            df['sea_fcl_freight_rate_id'] = df['row_uniq_id'].map(all_csv_row_rate_id_mappings)
            df['sea_fcl_freight_rate_id'] = df['sea_fcl_freight_rate_id'].astype('Int64')

            df_csv_url = csv_manager.df_to_csv_url(
                df,
                filename="reviewed_sea_fcl_freight_rates.csv",
                tenant=getattr(self.request_dto, 'tenant', None)
            )

        response_data = {"rate_detail_id": self.request_dto.rate_detail_id}
        if self.request_dto.rate_detail_session_id:
            errors_count = total_records - added_rates_count

            stats = RateDetailSessionStats(total_records=total_records,
                                           added_rates_count=added_rates_count, errors_count=errors_count)

            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id, self.request_dto.csv_url,
                                                   df_csv_url, stats)

        await self.rms_redis_helper.flush_redis_counts()

        return ReviewBulkSeaFclFreightRatesResponse.model_validate(response_data)

    async def _create_sea_fcl_freight_rates(self, rows: list[dict[str, Any]]) -> None:
        rate_dtos: list[BulkSeaFclFreightRateAttributes] = []

        for row in rows:
            rate_data = self._build_rate_data(row)

            rate_data['row_uniq_id'] = row.get('row_uniq_id')
            try:
                dto_dict = rate_data
                dto_dict['current_tenant'] = self.request_dto.current_tenant
                validated_rate = BulkSeaFclFreightRateAttributes.model_validate(rate_data)
                rate_dtos.append(validated_rate)
            except Exception as e:
                continue

        bulk_request = BulkCreateSeaFclFreightRateRequest(
            rate_detail_id=self.request_dto.rate_detail_id,
            sea_fcl_freight_rates=rate_dtos,

        )

        response = await BulkCreateSeaFclFreightRate(db_session=self.db_session, request_dto=bulk_request,
                                                     ).run()
        return response

    def _build_rate_data(self, row: dict[str, Any]) -> dict[str, Any]:

        self.set_haulage_services(row, row['services'] or {})


        response = {
            "rate_detail_id": self.request_dto.rate_detail_id,
            "rate_source_id": row.get("rate_source_id"),
            "operator_id": self._get_id(row.get("operator")),
            "commodity_id": self._get_id(row.get("commodity")),
            "container_id": self._get_id(row.get("container")),
            "trade_type": row.get("trade_type", TradeType.BOTH.value),
            "validity_start_date": row.get("validity_start_date").get("user_input"),
            "validity_end_date": row.get("validity_end_date").get("user_input"),
            "validity_basis": row.get("validity_basis").get("user_input"),
            "origin_free_days": self._get_freedays_dto(row, key="origin_free_days"),
            "destination_free_days": self._get_freedays_dto(row, key="destination_free_days"),
            "origin_storage_free_days": self._get_storage_free_days(row,
                                                                    applicability=ChargeCodeApplicability.ORIGIN.value),
            "destination_storage_free_days": self._get_storage_free_days(row,
                                                                         applicability=ChargeCodeApplicability.DESTINATION.value),
            "remarks": (row.get("remarks") or {}).get("user_input"),
            "services": self._build_services(row)
        }

        trip_types_details = self.set_trip_types(row)

        response.update(trip_types_details)
        origin_location_ids = self._get_origin_location_ids(row)
        response.update(origin_location_ids)
        origin_transportation_modes = self._get_origin_transportation_modes(row, origin_location_ids)
        response.update(origin_transportation_modes)

        destination_location_ids = self._get_destination_location_ids(row)
        response.update(destination_location_ids)

        destination_transportation_modes = self._get_destination_transportation_modes(row, destination_location_ids)
        response.update(destination_transportation_modes)

        movement_via_locations = self._get_movement_via_locations_data(row)

        response.update(movement_via_locations)
        return response

    def _build_services(self, row: dict[str, Any]) -> list[BulkSeaFclFreightRateService]:
        services: list[BulkSeaFclFreightRateService] = []
        services_data = row.get("services", {})
        added_services = row.get("added_services") or []

        for service_name, service_data in services_data.items():
            definition = self.SERVICE_DEFINITIONS.get(service_name.lower())

            if not service_name in added_services:
                continue

            if not definition:
                raise AppValidationError(details={"service_name": service_name})

            charges = []

            for code, charge in service_data.get("line_items", {}).items():
                rate_source_type = service_data.get('source', {}).get('rate_source_type', {}).get('user_input')
                if rate_source_type == SeaFclFreightRateServiceRateSourceType.INCLUDED_IN_FREIGHT.value:
                    continue

                charge_code_id = int(code.split("_")[-1])
                currency_val = charge.get("currency")

                if isinstance(currency_val, str):
                    currency = currency_val
                else:
                    currency = charge.get("currency", {}).get('alphabetic_code')

                unit = (charge.get("unit") or {}).get("user_input")

                value = charge.get("value", {}).get("user_input")

                value = float(value) if value else None

                charges.append(
                    RequestSeaFclFreightRateServiceCharge(
                        charge_code_id=charge_code_id,
                        currency=currency,
                        unit=unit,
                        value=value,
                    )
                )

            transportation_mode_key = definition.get("transportation_mode")
            transportation_mode = None

            if transportation_mode_key:
                transportation_mode = (row.get(transportation_mode_key) or {}).get("user_input")

            service_dto = BulkSeaFclFreightRateService(
                service_type=definition["service_type"],
                applicability=SeaFclFreightRateServiceApplicableAt(definition["applicability"]),
                payment_term=self._validate_payment_term(service_data),
                rate_source_type=self._validate_rate_source_type(service_name, service_data),
                transportation_leg=definition.get("transportation_leg"),
                transportation_mode=transportation_mode,
                charges=charges,
            )

            services.append(
                service_dto
            )

        return services

    async def _create_rate_detail_session(self, rate_detail_id: int) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": rate_detail_id,
                "session_type": RateDetailSessionSessionType.REVIEW,
                "data_format": "csv",
                "content": {"data": None},
                "state": RateDetailSessionState.IN_PROGRESS,
            }
        )
        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()

    async def _update_rate_detail_session(self, rate_detail_session_id: int, csv_url: str, df_csv_url: str,
                                          stats: RateDetailSessionStats) -> None:
        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": csv_url, "df_csv_url": df_csv_url}},
                "stats": stats.to_dict(),
            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()

    @staticmethod
    def _validate_payment_term(service_data):
        payment_term = service_data.get("payment_term", {}).get("user_input")
        if payment_term:
            payment_term = str(payment_term).lower()
        if payment_term in list(SeaFclFreightRateServicePaymentTerm._value2member_map_):
            return payment_term
        else:
            return None

    @staticmethod
    def _validate_rate_source_type(service_name, data):
        if service_name != ServiceType.SEA_FCL_FREIGHT.value:
            return (data.get("source").get('rate_source_type') or {}).get("user_input")

    @staticmethod
    def _get_id(obj: dict[str, Any] | None) -> int | None:
        return obj.get("id") if obj else None

    @staticmethod
    def _get_movement_via_locations_data(row: dict) -> dict[str, Any]:
        movement_via_location = row.get('movement_via_location')

        movement_via_location_id = movement_via_location.get('id') if movement_via_location else None

        movement_type = row.get("movement_type", {}).get("user_input")

        if movement_type == SeaFclFreightRateMovementType.DIRECT.value or not movement_via_location_id:
            return {"movement_via_location_ids": None, "movement_type": movement_type}

        if movement_via_location_id or movement_type == SeaFclFreightRateMovementType.TRANS.value:
            return {"movement_via_location_ids": [movement_via_location_id],
                    "movement_type": movement_type}

        return {"movement_via_location_ids": None, "movement_type": SeaFclFreightRateMovementType.DIRECT.value}

    @staticmethod
    def _remove_empty_fields(row: dict[str, Any]) -> dict[str, Any]:
        empty_values = {"", "null", "[]", "{}"}
        for k, v in row.items():
            if isinstance(v, str) and v.strip() in empty_values:
                row[k] = None
        return row

    def _get_origin_location_ids(self, row: dict[str, Any]) -> dict[str, int]:
        origin_location_id1 = self._get_id(row.get("origin_location1"))
        origin_location_id2 = self._get_id(row.get("origin_location2"))
        origin_location_id3 = self._get_id(row.get("origin_location3"))

        if not origin_location_id1 and not origin_location_id2:
            return {"origin_location_id1": origin_location_id3}

        if not origin_location_id1 or not origin_location_id2:
            origin_location_id = origin_location_id1 or origin_location_id2
            return {"origin_location_id1": origin_location_id, 'origin_location_id2': origin_location_id3}

        return {"origin_location_id1": origin_location_id1, 'origin_location_id2': origin_location_id2,
                'origin_location_id3': origin_location_id3}

    def _get_destination_location_ids(self, row: dict[str, Any]) -> dict[str, int]:
        destination_location_id1 = self._get_id(row.get("destination_location1"))
        destination_location_id2 = self._get_id(row.get("destination_location2"))
        destination_location_id3 = self._get_id(row.get("destination_location3"))

        if not destination_location_id1 and not destination_location_id2:
            return {"destination_location_id1": destination_location_id3}

        if not destination_location_id2 or not destination_location_id1:
            destination_location_id = destination_location_id1 or destination_location_id2
            return {"destination_location_id1": destination_location_id,
                    'destination_location_id2': destination_location_id3}

        return {"destination_location_id1": destination_location_id1,
                'destination_location_id2': destination_location_id2,
                'destination_location_id3': destination_location_id3}

    def _get_origin_transportation_modes(self, row: dict[str, Any], origin_location_ids: dict) -> dict[str, str]:
        origin_location_id2 = origin_location_ids.get("origin_location_id2")
        origin_location_id3 = origin_location_ids.get("origin_location_id3")

        origin_transportation_mode1 = (row.get("origin_transportation_mode1") or {}).get("user_input")
        origin_transportation_mode2 = (row.get("origin_transportation_mode2") or {}).get("user_input")

        if not origin_location_id3:
            origin_transportation_mode1 = origin_transportation_mode1 or origin_transportation_mode2

            return {"origin_transportation_mode1": origin_transportation_mode1}

        if not origin_location_id2:
            return {}

        return {"origin_transportation_mode1": origin_transportation_mode1,
                "origin_transportation_mode2": origin_transportation_mode2}

    def _get_destination_transportation_modes(self, row: dict[str, Any], destination_location_ids: dict) -> dict[
        str, str]:
        destination_location_id1 = destination_location_ids.get("destination_location_id1")
        destination_location_id2 = destination_location_ids.get("destination_location_id2")
        destination_location_id3 = destination_location_ids.get("destination_location_id3")

        destination_transportation_mode1 = (row.get("destination_transportation_mode1") or {}).get("user_input")
        destination_transportation_mode2 = (row.get("destination_transportation_mode2") or {}).get("user_input")

        if not destination_location_id3:
            origin_transportation_mode1 = destination_transportation_mode1 or destination_transportation_mode2

            return {"origin_transportation_mode1": origin_transportation_mode1}

        if not destination_location_id2:
            return {}

        return {"destination_transportation_mode1": destination_transportation_mode1,
                "destination_transportation_mode2": destination_transportation_mode2}

    @staticmethod
    def _get_freedays_dto(row, key: str) -> dict[str, Any]:
        data = row.get(key)

        return {
            "type": (data.get("type") or {}).get("user_input"),
            "total_free_days": int((data.get("total_free_days") or {}).get("user_input") or 0),

        }

    @staticmethod
    def _get_storage_free_days(row, applicability: str) -> dict[str, Any]:
        data = row.get(f"{applicability}_storage_free_days") or {}

        type = (data.get("type") or {}).get("user_input")
        count = int((data.get("total_free_days") or {}).get("user_input") or 0)

        if not type:
            return None
        else:
            response = {
                "type": type,
                "total_free_days": count,
            }

        return response

    async def set_redis_counts(self, total_records, processed_records, added_rates_count):
        errors_count = processed_records - added_rates_count
        dto = RateCsvProcessingCount(total_records=total_records,
                                     processed_records=processed_records,
                                     errors_count=errors_count,
                                     added_rates_count=added_rates_count)

        await self.rms_redis_helper.set_redis_counts(dto)

    def set_trip_types(self, row):
        trip_types = {
            "origin_trip_type_mode1": None,
            "origin_trip_type_mode2": None,
            "destination_trip_type_mode1": None,
            "destination_trip_type_mode2": None,

        }
        for applicability in [ChargeCodeApplicability.ORIGIN.value, ChargeCodeApplicability.DESTINATION.value]:
            for leg in ['1', '2']:
                trip_type_key = f"{applicability}_trip_type_mode{leg}"
                transportation_mode = (row.get(f"{applicability}_transportation_mode{leg}") or {}).get("user_input")

                if transportation_mode == SeaFclFreightRateTransportationMode.TRAILER.value:
                    trip_types[trip_type_key] = (row.get(trip_type_key) or {}).get("user_input")

        return trip_types

    def set_haulage_services(self, row, services_data: dict[str, Any]) -> None:
        service_types = list(services_data.keys())

        if not "origin-haulage_fcl_freight-l1" in service_types and "origin-haulage_fcl_freight-l2" in service_types:
            services_data["origin-haulage_fcl_freight-l1"] = services_data.pop("origin-haulage_fcl_freight-l2")
            row['origin_transportation_mode1'] = row.pop('origin_transportation_mode2')
            row['origin_trip_type_mode1'] = row.pop('destination_trip_type_mode2')
            added_services = row.get("added_services") or []
            added_services = [x for x in added_services if x != "origin-haulage_fcl_freight-l2"]
            added_services.append("origin-haulage_fcl_freight-l1")
            row["added_services"] = added_services

        if not "destination-haulage_fcl_freight-l1" in service_types and "destination-haulage_fcl_freight-l2" in service_types:
            services_data["destination-haulage_fcl_freight-l1"] = services_data.pop(
                "destination-haulage_fcl_freight-l2")
            row['destination_transportation_mode1'] = row.pop('destination_transportation_mode2')
            row['destination_trip_type_mode1'] = row.pop('destination_trip_type_mode2')
            added_services = row.get("added_services") or []
            added_services = [x for x in added_services if x != "destination-haulage_fcl_freight-l2"]
            added_services.append("destination-haulage_fcl_freight-l1")
            row["added_services"] = added_services

