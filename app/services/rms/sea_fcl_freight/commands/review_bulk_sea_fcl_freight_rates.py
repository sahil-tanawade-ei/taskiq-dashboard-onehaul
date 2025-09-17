from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.schemas.bulk_create_sea_fcl_freight_rate import (
    BulkCreateSeaFclFreightRateRequest,
    BulkSeaFclFreightRateAttributes,
    BulkSeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.schemas.create_sea_fcl_freight_rate_attributes import \
    RequestSeaFclFreightRateServiceCharge
from app.services.rms.sea_fcl_freight.schemas.review_bulk_sea_fcl_freight_rates import (
    ReviewBulkSeaFclFreightRatesRequest,
    ReviewBulkSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


class ReviewBulkSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: ReviewBulkSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=self.db_session)

    async def execute(self) -> ReviewBulkSeaFclFreightRatesResponse:
        rate_detail = await self.rate_detail_repo.find_by_id(self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})

        for batch in CSVManager().csv_url_to_json_batches(self.request_dto.csv_url, batch_size=20):
            valid_rows = []

            for row in batch:
                row = deep_parse_json(row)

                if not str(row.get("is_valid", "")).lower() == "true":
                    row = self._remove_empty_fields(row)
                    valid_rows.append(row)

            if valid_rows:
                await self._create_sea_fcl_freight_rates(valid_rows)

        return ReviewBulkSeaFclFreightRatesResponse.model_validate(
            {"rate_detail_id": self.request_dto.rate_detail_id}
        )

    async def _create_sea_fcl_freight_rates(self, valid_rows: list[dict]):
        rate_dtos: list[BulkSeaFclFreightRateAttributes] = []

        for row in valid_rows:
            services: list[BulkSeaFclFreightRateService] = []

            for service_name, service_data in row.get("services", {}).items():
                charges: list[RequestSeaFclFreightRateServiceCharge] = []

                for code, charge in service_data.get("line_items", {}).items():
                    charges.append(
                        RequestSeaFclFreightRateServiceCharge(
                            charge_code_id=int(code.split("_")[-1]),
                            currency=charge["currency"]["alphabetic_code"],
                            unit=charge.get("unit"),
                            value=float(charge.get("value", 0)) if charge.get("value") else None,
                        )
                    )

                services.append(
                    BulkSeaFclFreightRateService(
                        service_type=self._get_service_data(service_name).get("service_type"),
                        applicable_at=self._get_service_data(service_name).get("applicable_at"),
                        payment_term=service_data.get("payment_term"),
                        rate_source_type=(
                            service_data.get("source", {}).get("rate_source_type")
                            if "source" in service_data
                            else None
                        ),
                        charges=charges,
                    )
                )

            rate_data = {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "movement_type": row.get("movement_type"),
                "movement_via_location_id": row.get("movement_via_location"),
                "origin_location_id1": row.get("origin_location1", {}).get("id"),
                "origin_transportation_mode1": row.get("origin_transportation_mode1"),
                "origin_location_id2": (row.get("origin_location2") or {}).get("id"),
                "origin_transportation_mode2": row.get("origin_transportation_mode2"),
                "origin_location_id3": (row.get("origin_location3") or {}).get("id"),
                "destination_location_id1": row.get("destination_location1", {}).get("id"),
                "destination_transportation_mode1": row.get("destination_transportation_mode1"),
                "destination_location_id2": (row.get("destination_location_id2") or {}).get("id"),
                "destination_transportation_mode2": row.get("destination_transportation_mode2"),
                "destination_location_id3": (row.get("destination_location_id3") or {}).get("id"),
                "rate_source_id": row.get("rate_source_id"),
                "operator_id": row.get("operator", {}).get("id"),
                "commodity_id": row.get("commodity", {}).get("id"),
                "container_id": row.get("container", {}).get("id"),
                "trade_type": row.get("trade_type"),

                "validity_start_date": row.get("validity_start_date"),
                "validity_end_date": row.get("validity_end_date"),
                "validity_basis": row.get("validity_basis"),
                "origin_free_days": row.get("origin_free_days"),
                "destination_free_days": row.get("destination_free_days"),
                "remarks": row.get("remarks"),
                "services": services,
            }
            import ipdb; ipdb.set_trace()

            rate_dtos.append(BulkSeaFclFreightRateAttributes.model_validate(rate_data))

        bulk_request = BulkCreateSeaFclFreightRateRequest(
            rate_detail_id=self.request_dto.rate_detail_id,
            sea_fcl_freight_rates=rate_dtos,
        )

        # TODO: persist bulk_request using repository/command
        return bulk_request

    @staticmethod
    def _get_service_data(service_name: str) -> dict:
        if service_name.lower() == "sea_fcl_freight":
            return {
                "service_type": ServiceType.SEA_FCL_FREIGHT,
                "applicable_at": "not_specified",
            }
        elif service_name.lower() == "origin_sea_fcl_local":
            return {
                "service_type": ServiceType.SEA_FCL_LOCAL,
                "applicable_at": "origin",
            }
        elif service_name.lower() == "destination_sea_fcl_local":
            return {
                "service_type": ServiceType.SEA_FCL_LOCAL,
                "applicable_at": "destination",
            }
        else:
            raise AppValidationError(details={"service_name": service_name})

    @staticmethod
    def _remove_empty_fields(row: dict) -> dict:
        for k, v in row.items():
            if v in ["", "null", "[]", "{}"]:
                row[k] = None
        return row
