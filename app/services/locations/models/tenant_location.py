from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship, validates
from utility_app.constants.enums.location_enums import LocationType, LocationFacilityType

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantLocation(PrimaryDbBaseModel):
    __tablename__ = "tenant_locations"

    id = Column(Integer, primary_key=True)

    name = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    type = Column(String, nullable=False, index=True)
    facility_type = Column(String, nullable=True, index=True)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    country_code = Column(String, nullable=True)
    mobile_country_code = Column(String, nullable=True)

    continent_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    country_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    region_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    sub_region_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    locality_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    sub_locality_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)
    city_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)

    postal_code = Column(String, nullable=True, index=True)
    unlo_code = Column(String, nullable=True)
    iata_code = Column(String, nullable=True)

    time_zone = Column(String, nullable=True)
    location_icon = Column(String, nullable=True)

    data_source = Column(String, nullable=True)
    data_source_id = Column(String, nullable=True)

    owner_id = Column(Integer, nullable=True, index=True)
    owner_type = Column(String, nullable=True, index=True)

    # =========================== Relationships =========================

    continent = relationship("TenantLocation", remote_side="TenantLocation.id",
                             foreign_keys="TenantLocation.continent_id",
                             backref="continent_children")
    country = relationship("TenantLocation", remote_side="TenantLocation.id", foreign_keys="TenantLocation.country_id",
                           backref="country_children")
    region = relationship("TenantLocation", remote_side="TenantLocation.id", foreign_keys="TenantLocation.region_id",
                          backref="region_children")
    sub_region = relationship("TenantLocation", remote_side="TenantLocation.id",
                              foreign_keys="TenantLocation.sub_region_id",
                              backref="sub_region_children")
    city = relationship("TenantLocation", remote_side="TenantLocation.id", foreign_keys="TenantLocation.city_id",
                        backref="city_children")

    locality = relationship("TenantLocation", remote_side="TenantLocation.id",
                            foreign_keys="TenantLocation.locality_id",
                            backref="locality_children")

    sub_locality = relationship("TenantLocation", remote_side="TenantLocation.id",
                                foreign_keys="TenantLocation.sub_locality_id",
                                backref="sub_locality_children")

    def __repr__(self):
        return (
            f"<Location {self.name}>, ID: {self.id}, Type: {self.type}, Facility Type: {self.facility_type}>,"
            f" Latitude: {self.latitude}, Longitude: {self.longitude}>, Country Code: {self.country_code},"
            f" Mobile Country Code: {self.mobile_country_code}>, Continent ID: {self.continent_id},"
            f" Country ID: {self.country_id}>, Region ID: {self.region_id}, Sub-region ID: {self.sub_region_id}>,"
            f" Locality ID: {self.locality_id}, Sub-locality ID: {self.sub_locality_id}>, Postal Code: {self.postal_code},"
            f" UNLO Code: {self.unlo_code}>, IATA Code: {self.iata_code}>, Time Zone: {self.time_zone}>,"
            f" Location Icon: {self.location_icon}>, Data Source: {self.data_source}>, Data Source ID: {self.data_source_id}>,"
        )

    @validates("type")
    def validate_type(self, key, value):
        if value not in LocationType._value2member_map_:
            raise ValueError(f"Invalid location type: {value}")
        return value

    @validates("facility_type")
    def validate_facility_type(self, key, value):
        if self.type != LocationType.FACILITY.value and value is None:
            raise ValueError("Facility type must be provided for facility locations.")

        if value is not None and value.value not in LocationFacilityType._value2member_map_:
            raise ValueError(f"Invalid facility type: {value} for location type: {self.type}")

    @validates("continent_id")
    def validate_continent_id(self, key, value):
        if self.type != LocationType.CONTINENT.value and value is None:
            raise ValueError("Continent ID must be provided for location.")

    @validates("country_id")
    def validate_country_id(self, key, value):
        if self.type not in [LocationType.COUNTRY.value, LocationType.CONTINENT.value] and value is None:
            raise ValueError("Country ID must be provided for location.")
        return value

    @validates("region_id")
    def validate_region_id(self, key, value):
        if self.type not in [
            LocationType.COUNTRY.value,
            LocationType.CONTINENT.value,
            LocationType.REGION.value,
        ] and value is None:
            raise ValueError("Region ID must be provided for location.")
        return value
