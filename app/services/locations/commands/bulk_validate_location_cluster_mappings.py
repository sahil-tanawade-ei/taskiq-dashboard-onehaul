import json
import copy
from typing import Any
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.extensions.utils.read_file import ReadFile
from utility_app.services.locations.commands.search_typesense_locations import (
    SearchTypesenseLocations,
)
from utility_app.services.locations.schemas.search_typesense_locations import (
    SearchTypeSenseLocationsRequest,
)
from app.constants.enums.location_enums import ClusterMappingSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.location_cluster_repository import LocationClusterRepository
from app.services.locations.schemas.bulk_validate_location_cluster_mappings import (
    BulkValidateLocationMappingRequest,
    BulkValidateLocationMappingResponse,
)
from app.services.locations.commands.update_location_cluster_session import UpdateLocationClusterSession
from app.services.locations.schemas.update_location_cluster_session import UpdateClusterLocationSessionRequest
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


class BulkValidateClusterLocationMappings(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateLocationMappingRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.location_cluster_repo = LocationClusterRepository(db_session=db_session)

    async def execute(self) -> BulkValidateLocationMappingResponse:
        location_cluster = await self._get_location_cluster()
        csv_manager = CSVManager()
        read_file = ReadFile(self.request_dto.csv_url)
        new_df = pd.DataFrame()
        file_data = read_file.read_csv_in_batches(chunksize=5)
        count = 0
        for chunk in file_data:
            batch = self._prepare_batch(chunk)
            for idx, row in batch.iterrows():
                count += 1
                row = self._prepare_row(row)
                row_copy = copy.deepcopy(row)
                row_copy = await self._validate_row(row_copy, new_df)
                new_df = pd.concat([new_df, pd.DataFrame([row_copy])], ignore_index=True)
        
        csv_url = csv_manager.df_to_csv_url(
            new_df,
            f"bulk-cluster-location-validated-{location_cluster.id}.csv"
        )

        if self.request_dto.cluster_session_id:
            update_dto = UpdateClusterLocationSessionRequest.model_validate(
                {"id": self.request_dto.cluster_session_id, "content": {"data": {"url": csv_url}}, "state": ClusterMappingSessionState.ACTIVE}
            )
            await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()

        await self.db_session.commit()
        
        return 

    async def _get_location_cluster(self):
        location_cluster = await self.location_cluster_repo.find_by("id", self.request_dto.cluster_id)
        if not location_cluster:
            raise AppValidationError(details={"cluster_id": "Cluster not found."})
        return location_cluster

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
        batch['row_uniq_id'] = batch.apply(lambda _: str(BulkValidateClusterLocationMappings._generate_random_uuid()), axis=1)
        return batch

    async def _validate_row(self, row: dict[str, Any], new_df) -> dict[str, Any]:
        await self.validate_location(row, new_df)
        if row.get("error"):
            row["error"] = json.dumps(row["error"])
        return row

    async def validate_location(self, row, new_df) -> None:
        facility_type = LocationFacilityType.SEAPORT.value
        place_name = row.get("place_name") or ""
        postal_code = row.get("postal_code") or ""
        unlo_code = row.get("unlo_code") or ""

        if (not place_name) and (not postal_code) and (not unlo_code):
            return self._add_error(row, "empty_row", "Empty Row no values")

        if not place_name:
            self._add_error(row, "place_name", "Place Name is Mandatory")
            return

        val_parts = []
        if place_name:
            val_parts.append(str(place_name))
        if postal_code:
            val_parts.append(str(postal_code))
        if unlo_code:
            val_parts.append(str(unlo_code))
        val = " ".join(val_parts).strip()

        filters = {
            "search_query": val,
            "type": LocationType.FACILITY.value,
            "facility_type": facility_type
        }

        loc = await self._search_location(filters)
        if loc.get("main_location"):
            main = loc["main_location"]
            loc_id = main.get("id")

            existing_ids = set()
            if not new_df.empty and "location_id" in new_df.columns:
                for v in new_df["location_id"].dropna().tolist():
                    existing_ids.add(str(v))

            if loc_id is not None and str(loc_id) in existing_ids:
                self._add_error(row, "duplicate_location", f"Duplicate location {val} found in file")
                return

            row["location_data"] = json.dumps(main)
            row["location_id"] = loc_id
            return
        else:
            row["location_data"] = None
            row["location_id"] = None
            self._add_error(row, "place_name", f"location {val} is not found", loc.get("suggestions"))
            return

    @staticmethod
    async def _search_location(filters) -> dict[str, Any]:
        ts_payload = {"filters": filters}
        ts_req = SearchTypeSenseLocationsRequest.model_validate(ts_payload)
        ts_resp = SearchTypesenseLocations(ts_req).run()
        for loc in ts_resp.data:
            loc.pop("highlights", None)
        main_location = ts_resp.data[0] if (ts_resp.data and ts_resp.data[0].get("confidence_score", 0) >= 0.7) else None
        suggestions = [l for l in ts_resp.data if l.get("confidence_score", 0) >= 0.4] if not main_location else []
        return {"main_location": main_location, "suggestions": suggestions}

    def _add_error(self, row: dict[str, Any], field: str, message: str, suggestions: list | None = None) -> None:
        row.setdefault("error", {})
        row["error"].setdefault(field, {})
        row["error"][field]["message"] = message
        if suggestions:
            row["error"][field]["suggestions"] = suggestions
        row["is_valid"] = False

    @staticmethod
    def _generate_random_uuid() -> str:
        import uuid
        return str(uuid.uuid4())


    async def _update_cluster_location_session(self, cluster_location_session_id: int, csv_url: str, df_csv_url: str) -> None:
        update_dto = UpdateClusterLocationSessionRequest.model_validate(
            {
                "id": cluster_location_session_id,
                "state": ClusterMappingSessionState.ACTIVE,
                "content": {"data": {"url": csv_url, "df_csv_url": df_csv_url}},
            }
        )

        await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()


