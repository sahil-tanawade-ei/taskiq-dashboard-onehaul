from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType, ClusterLocationTypes

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.core.base_hooks import BaseHooks
from app.core.error_handler import AppValidationError
from app.core.hook_decorators import before_flush
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.schemas.tenant_location import (
    TenantLocationRead,
    TenantLocationWithCountryRead,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate

ALLOWED_FACILITY_TYPES = [LocationFacilityType.SEAPORT.value, LocationFacilityType.ICD.value]
ALLOWED_CLUSTER_LOCATION_TYPES = [ClusterLocationTypes.SEAPORT.value, ClusterLocationTypes.ICD.value,
                                  ClusterLocationTypes.LOCALITY.value, ClusterLocationTypes.POSTAL_CODE.value]


class SeaFclFreightRateHook(BaseHooks):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SeaFclFreightRate)
        self.tenant_location_repo = TenantLocationRepository(db_session=db_session)
        self._locations = None

    @before_flush
    async def validate_locations(self, instance: SeaFclFreightRate):
        locations = await self._find_locations_data(instance=instance)

        location_dict = {loc.id: loc for loc in locations}

        self._validate_origin_location(instance=instance, location_dict=location_dict)
        self._validate_origin_leg1(instance=instance, location_dict=location_dict)
        self._validate_origin_main_port(instance=instance, location_dict=location_dict)
        self._validate_destination_main_port(instance=instance, location_dict=location_dict)
        self._validate_destination_leg1(instance=instance, location_dict=location_dict)
        self._validate_destination_location(instance=instance, location_dict=location_dict)
        self._validate_movement_via_location(instance=instance, location_dict=location_dict)
        self._validate_location_countries(instance=instance, location_dict=location_dict)

    # ========================== Private Methods =========================

    @staticmethod
    def _validate_origin_location(
            instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]
    ):

        if instance.origin_location_id is None:
            raise AppValidationError(details={"error": "Origin location is required."})

        origin_location = location_dict.get(instance.origin_location_id)

        if origin_location is None:
            raise AppValidationError(details={"error": "Origin location not found."})

        if (origin_location.type == LocationType.FACILITY.value or (
                origin_location.type == LocationType.CLUSTER.value)):
            pass
        else:
            raise AppValidationError(details={"error": "Origin location must be a facility or a cluster."})


        if (
                origin_location.type == LocationType.FACILITY.value and origin_location.facility_type in ALLOWED_FACILITY_TYPES
                or (
                origin_location.type == LocationType.CLUSTER.value
                and all(
            facility in ALLOWED_CLUSTER_LOCATION_TYPES for facility in origin_location.cluster_location_types)
        )
        ):
            pass
        else:
            raise AppValidationError(details={"error": "Origin location must be a seaport or ICD."})

        locations = [
            instance.origin_leg1_location_id, instance.destination_location_id,
            instance.destination_leg1_location_id, instance.destination_main_port_id
        ]

        filtered_locations = [loc for loc in locations if loc is not None]

        if instance.origin_location_id in filtered_locations:
            raise AppValidationError(details={"error": "Origin location must be unique."})

    @staticmethod
    def _validate_origin_leg1(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        pass

    @staticmethod
    def _validate_origin_main_port(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        if instance.origin_main_port_id is None:
            raise AppValidationError(details={"error": "Origin main port is required."})

        origin_main_port = location_dict.get(instance.origin_main_port_id)

        if origin_main_port is None:
            raise AppValidationError(details={"error": "Origin main port not found."})

        if (
                origin_main_port.type == LocationType.FACILITY.value and origin_main_port.facility_type == LocationFacilityType.SEAPORT.value
                or
                origin_main_port.type == LocationType.CLUSTER.value and ClusterLocationTypes.SEAPORT.value in origin_main_port.cluster_location_types
        ):
            pass
        else:
            raise AppValidationError(details={"error": "Origin main port must be a seaport."})

        if instance.origin_main_port_id == instance.destination_main_port_id:
            raise AppValidationError(details={"error": "Origin main port can not same as destination."})

    @staticmethod
    def _validate_destination_main_port(instance: SeaFclFreightRate,
                                        location_dict: dict[int, TenantLocationRead]):
        if instance.destination_main_port_id is None:
            raise AppValidationError(details={"error": "Destination main port is required."})

        destination_main_port = location_dict.get(instance.destination_main_port_id)

        if destination_main_port is None:
            raise AppValidationError(details={"error": "Destination main port not found."})

        if (
                destination_main_port.type == LocationType.FACILITY.value and destination_main_port.facility_type == LocationFacilityType.SEAPORT.value
                or
                destination_main_port.type == LocationType.CLUSTER.value and ClusterLocationTypes.SEAPORT.value in destination_main_port.cluster_location_types
        ):
            pass
        else:
            raise AppValidationError(details={"error": "Destination main port must be a seaport."})



        if instance.destination_main_port_id == instance.origin_main_port_id:
            raise AppValidationError(
                details={"error": "Destination main port can not same as origin."})

    @staticmethod
    def _validate_destination_leg1(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        pass

    @staticmethod
    def _validate_destination_location(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        if instance.destination_location_id is None:
            raise AppValidationError(details={"error": "Destination location is required."})
        destination_location = location_dict.get(instance.destination_location_id)
        if destination_location is None:
            raise AppValidationError(details={"error": "Destination location not found."})


        if (destination_location.type == LocationType.FACILITY.value or (
                destination_location.type == LocationType.CLUSTER.value)):
            pass
        else:
            raise AppValidationError(details={"error": "Destination location must be a facility or a cluster."})

        if (
                destination_location.type == LocationType.FACILITY.value and destination_location.facility_type in ALLOWED_FACILITY_TYPES
                or (
                destination_location.type == LocationType.CLUSTER.value
                and all(
            facility in ALLOWED_CLUSTER_LOCATION_TYPES for facility in destination_location.cluster_location_types)
        )
        ):
            pass
        else:
            raise AppValidationError(details={"error": "Destination location must be a seaport or ICD."})

        locations = [
            instance.origin_location_id, instance.origin_leg1_location_id,
            instance.origin_main_port_id, instance.destination_leg1_location_id
        ]

        filtered_locations = [loc for loc in locations if loc is not None]

        if instance.destination_location_id in filtered_locations:
            raise AppValidationError(details={"error": "Destination location must be unique."})

    @staticmethod
    def _validate_movement_via_location(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        if instance.movement_type == SeaFclFreightRateMovementType.DIRECT.value:
            if instance.movement_via_location_id is not None:
                raise AppValidationError(
                    details={
                        "movement_via_location_id": "Movement via location must be empty for direct movement type."})
            return

        if not instance.movement_via_location_ids:
            raise AppValidationError(details={"movement_via_location_ids": "Movement via location not found."})

        movement_via_location = []

        for location in instance.movement_via_location_ids:
            if location in location_dict:
                movement_via_location.append(location_dict.get(location))

        locations = [
            instance.origin_location_id, instance.origin_leg1_location_id,
            instance.origin_main_port_id, instance.destination_main_port_id,
            instance.destination_leg1_location_id, instance.destination_location_id
        ]

        if instance.movement_via_location_id in [loc for loc in locations if loc is not None]:
            raise AppValidationError(details={"movement_via_location_id": "Movement via location must be unique."})

        existing_location_countries = set()

        for loc_id in locations:
            if loc_id is not None and loc_id in location_dict:
                existing_location_countries.add(location_dict[loc_id].country_id)
        for location in movement_via_location:
            if location.country_id in existing_location_countries:
                raise AppValidationError(
                    details={
                        "movement_via_location_id": "Movement via location country must be different from other locations."}
                )

    @staticmethod
    def _validate_location_countries(instance: SeaFclFreightRate, location_dict: dict[int, TenantLocationRead]):
        locations = [
            instance.origin_location_id, instance.origin_leg1_location_id,
            instance.origin_main_port_id, instance.destination_main_port_id,
            instance.destination_leg1_location_id, instance.destination_location_id
        ]
        country_ids = set()
        for loc_id in locations:
            if loc_id is not None and loc_id in location_dict:
                country_ids.add(location_dict[loc_id].country_id)
                if location_dict[loc_id].type == LocationType.CLUSTER.value:
                    country_ids.add(location_dict[loc_id].id)

        if len(country_ids) < 2:
            raise AppValidationError(
                details={
                    "error": "At least two different countries are required among the locations."}
            )

    async def _find_locations_data(self, instance: SeaFclFreightRate):
        if self._locations is not None:
            return self._locations

        location_ids = [
            instance.origin_location_id, instance.origin_leg1_location_id,
            instance.origin_main_port_id, instance.destination_main_port_id,
            instance.destination_leg1_location_id, instance.destination_location_id
        ]

        location_ids = list(set([loc_id for loc_id in location_ids if loc_id is not None]))

        if instance.movement_via_location_ids:
            location_ids = location_ids + instance.movement_via_location_ids

        location_query = (
            select(TenantLocation)
            .options(selectinload(TenantLocation.country))
            .where(TenantLocation.id.in_(location_ids))
        )
        locations = await self.tenant_location_repo.execute_query(location_query)
        self._locations = [TenantLocationWithCountryRead.model_validate(location) for location in locations]
        return self._locations
