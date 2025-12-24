import copy
import json
from typing import Any

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.location_enums import (
    LocationFacilityType,
    LocationType,
    TypesenseLocationPreset,
)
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
from app.services.locations.commands.update_location_cluster_session import (
    UpdateLocationClusterSession,
)
from app.services.locations.repositories.location_cluster_repository import (
    LocationClusterRepository,
)
from app.services.locations.schemas.bulk_validate_location_cluster_mappings import (
    BulkValidateLocationMappingRequest,
    BulkValidateLocationMappingResponse,
)
from app.services.locations.schemas.update_location_cluster_session import (
    UpdateClusterLocationSessionRequest,
)
from app.utils.csv_manager import CSVManager
from app.utils.json_helper import deep_parse_json


class BulkValidateClusterLocationMappings(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateLocationMappingRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.location_cluster_repo = LocationClusterRepository(db_session=db_session)
        self.cluster_location_type = None

    async def execute(self) -> BulkValidateLocationMappingResponse:
        location_cluster = await self._get_location_cluster()
        self.cluster_location_type = location_cluster.cluster_location_types if location_cluster else ''
        csv_manager = CSVManager()
        read_file = ReadFile(self.request_dto.csv_url)
        new_df = pd.DataFrame()
        total_errors = 0
        total_auto_detections = 0

        try:
            file_data = read_file.read_csv_in_batches(chunksize=50)
            for chunk in file_data:
                batch = self._prepare_batch(chunk)
                for idx, row in batch.iterrows():
                    row = self._prepare_row(row)

                    if self._is_empty_row(row):
                        continue

                    self.errors_count = 0
                    self.total_auto_detections_count = 0

                    row_copy = copy.deepcopy(row)
                    row_copy = await self._validate_row(row_copy, new_df)

                    row_copy["errors_count"] = self.errors_count

                    total_errors += self.errors_count
                    total_auto_detections += self.total_auto_detections_count

                    new_df = pd.concat([new_df, pd.DataFrame([row_copy])], ignore_index=True)


            if new_df.empty:
                if self.request_dto.cluster_session_id:
                    update_dto = UpdateClusterLocationSessionRequest.model_validate(
                        {
                            "id": self.request_dto.cluster_session_id,
                            "content": {"data": {"error": "Empty DataFrame cannot be converted to CSV"}},
                            "state": ClusterMappingSessionState.FAILED,
                        }
                    )
                    await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
                    await self.db_session.commit()
                return

            def _to_json(v):
                if isinstance(v, (dict, list)):
                    return json.dumps(v, ensure_ascii=False)
                return v

            for col in new_df.columns:
                new_df[col] = new_df[col].apply(_to_json)

            if "is_valid" in new_df.columns:
                new_df["is_valid"] = new_df["is_valid"].apply(
                    lambda x: "true" if x is True else "false" if x is False else x
                )

            try:
                csv_url = csv_manager.df_to_csv_url(
                    new_df,
                    f"bulk-cluster-location-validated-{location_cluster.id}.csv"
                )
            except Exception as e:
                if self.request_dto.cluster_session_id:
                    update_dto = UpdateClusterLocationSessionRequest.model_validate(
                        {
                            "id": self.request_dto.cluster_session_id,
                            "content": {"data": {"error": str(e)}},
                            "state": ClusterMappingSessionState.FAILED,
                        }
                    )
                    await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
                    await self.db_session.commit()
                raise

            if self.request_dto.cluster_session_id:
                update_dto = UpdateClusterLocationSessionRequest.model_validate(
                    {
                        "id": self.request_dto.cluster_session_id,
                        "content": {"data": {"url": csv_url}},
                        "state": ClusterMappingSessionState.ACTIVE,
                    }
                )
                await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()

            await self.db_session.commit()
            return
        except Exception as e:
            try:
                if self.request_dto.cluster_session_id:
                    update_dto = UpdateClusterLocationSessionRequest.model_validate(
                        {
                            "id": self.request_dto.cluster_session_id,
                            "content": {"data": {"error": str(e)}},
                            "state": ClusterMappingSessionState.FAILED,
                        }
                    )
                    await UpdateLocationClusterSession(db_session=self.db_session, request_dto=update_dto).run()
                    await self.db_session.commit()
            except Exception:
                pass
            raise

    async def _get_location_cluster(self):
        location_cluster = await self.location_cluster_repo.find_by("id", self.request_dto.cluster_id)
        if not location_cluster:
            raise AppValidationError(details={"cluster_id": "Cluster not found."})
        return location_cluster

    def _prepare_row(self, row) -> dict:
        row = row.to_dict()
        for k, v in row.items():
            if v in ["", "null", "[]", "{}", None]:
                row[k] = None
        return deep_parse_json(row)

    def _prepare_batch(self, batch: pd.DataFrame) -> pd.DataFrame:
        batch["error"] = pd.Series([{}] * len(batch), index=batch.index)
        batch["is_valid"] = pd.Series([True] * len(batch), index=batch.index)
        batch["row_uniq_id"] = batch.apply(lambda _: str(self._generate_random_uuid()), axis=1)
        return batch

    async def _validate_row(self, row: dict[str, Any], new_df) -> dict[str, Any]:
        if "error" not in row or row["error"] is None:
            row["error"] = {}
        await self.validate_location(row, new_df)
        return row

    async def validate_location(self, row, new_df) -> None:
        geo_types = {
            LocationType.POSTAL_CODE.value,
            LocationType.LOCALITY.value,
        }

        is_geo = any(t in geo_types for t in self.cluster_location_type)

        search_type = (
            self.cluster_location_type if is_geo else LocationType.FACILITY.value
        )

        facility_type = (
            None if is_geo else self.cluster_location_type
        )

        place_name = (row.get("place_name") or "").strip()
        city_name = (row.get("city_name") or "").strip()
        postal_code = str(row.get("postal_code")) if row.get("postal_code") else ''
        unlo_code = (row.get("unlo_code") or "").strip()
        locality_name = (row.get("locality_name") or "").strip()
        sub_region_name = (row.get("district_/_county") or "").strip()
        region_name = (row.get("state_/_province") or "").strip()
        country_name = (row.get("country_name") or row.get("country") or "").strip()
            
        if LocationType.LOCALITY.value in self.cluster_location_type and not city_name:
            return self._add_row_error(row, "location_error", None, "City Name is Mandatory", None)

        if LocationType.POSTAL_CODE.value in self.cluster_location_type and not postal_code:
            return self._add_row_error(row, "location_error", None, "Postal Code is Mandatory", None)

        if is_geo and not country_name:
            return self._add_row_error(row, "location_error", None, "Country Name is Mandatory", None)

        if self.cluster_location_type in (LocationFacilityType.SEAPORT.value, LocationFacilityType.ICD.value) and not unlo_code:
            return self._add_row_error(row, "location_error", None, "UNLO Code is Mandatory", None)
        
        parts = [p for p in (city_name ,place_name, postal_code, unlo_code) if p]
        val = " ".join(parts).strip()
 
        filters = {"search_query": val}
        
        if facility_type: 
            facility = {"facility_type": facility_type}
            filters.update(facility)
        if search_type: 
            search_type = {"type": search_type}
            filters.update(search_type)
        if country_name: 
            country = {"country_name": country_name}
            filters.update(country)
        if region_name: 
            region = {"region_name": region_name}
            filters.update(region)
        if sub_region_name: 
            sub_region = {"sub_region_name": sub_region_name}
            filters.update(sub_region)
            
        loc = await self._search_location(filters)

        main = loc.get("main_location")
        if main:
            loc_id = main.get("id")
            existing_ids = set(str(v) for v in (new_df["location_id"].dropna().tolist() if (hasattr(new_df, "empty") and not new_df.empty and "location_id" in new_df.columns) else []))
            if loc_id is not None and str(loc_id) in existing_ids:
                return self._add_row_error(row, "location_error", val, f"Duplicate location {val} found in file", None)

            clean_main = self._clean_error_keys_data(main.copy())
            clean_main["is_auto_detected"] = True
            self.total_auto_detections_count = getattr(self, "total_auto_detections_count", 0) + 1

            row["location_data"] = clean_main
            row["location_id"] = loc_id
            return

        row["location_data"] = None
        row["location_id"] = None
        return self._add_row_error(row, "location_error", val, f"location {val} is not found", loc.get("suggestions"))

    async def _search_location(self, filters) -> dict[str, Any]:
        ts_payload = {"filters": filters, "typesense_preset": TypesenseLocationPreset.LOCATION_VALIDATION}
        ts_req = SearchTypeSenseLocationsRequest.model_validate(ts_payload)
        ts_resp = SearchTypesenseLocations(ts_req).run()
        for loc in ts_resp.data:
            loc.pop("highlights", None)
        main_location = ts_resp.data[0] if (ts_resp.data and ts_resp.data[0].get("confidence_score", 0) >= 0.7) else None
        suggestions = [l for l in ts_resp.data if l.get("confidence_score", 0) >= 0.4] if not main_location else []
        return {"main_location": main_location, "suggestions": suggestions}

    def _add_row_error(self, row: dict[str, Any], key: str, value: str | None, message: str, suggestions: list | None) -> None:
        loc_err = {
            "user_input": value,
            "suggestions": {"values": suggestions},
            "error_message": message,
        }

        if key == "location_error":
            row["location_data"] = loc_err
            row["location_id"] = None
        else:
            row[key] = {"user_input": value, "suggestions": {"values": suggestions}, "error_message": message}

        row["is_valid"] = False
        self.errors_count = getattr(self, "errors_count", 0) + 1

    def _add_nested_data_error(self, data: dict[str, Any], value: str | None, message: str, suggestions: list | None) -> dict[str, Any]:
        data["error_message"] = message
        data["user_input"] = value
        data["suggestions"] = {"values": suggestions}
        self.errors_count = getattr(self, "errors_count", 0) + 1
        return data

    def _clean_error_keys_data(self, location_input_data) -> dict[str, Any]:
        transient_keys = {"error_message", "user_input", "suggestions", "is_auto_detected"}
        return {k: v for k, v in location_input_data.items() if k not in transient_keys}

    @staticmethod
    def _generate_random_uuid() -> str:
        import uuid
        return str(uuid.uuid4())
    
    def _is_empty_row(self, row: dict) -> bool:
        keys = (
            "place_name",
            "city_name",
            "postal_code",
            "unlo_code",
            "locality_name",
            "district_/_county",
            "state_/_province",
            "country_name",
            "country",
        )
        for k in keys:
            v = row.get(k)
            if v is None:
                continue
            if isinstance(v, str):
                if v.strip() == "":
                    continue
                return False
            return False
        return True