from sqlalchemy import Float, ForeignKey, String, Boolean, Integer, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantLocation(PrimaryDbBaseModel):
    __tablename__ = "tenant_locations"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String, nullable=False)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    facility_type: Mapped[str | None] = mapped_column(String, nullable=True, index=True)

    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    country_code: Mapped[str | None] = mapped_column(String, nullable=True)
    mobile_country_code: Mapped[str | None] = mapped_column(String, nullable=True)

    continent_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    country_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    region_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    sub_region_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    locality_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    sub_locality_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    city_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)

    postal_code: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    unlo_code: Mapped[str | None] = mapped_column(String, nullable=True)
    iata_code: Mapped[str | None] = mapped_column(String, nullable=True)

    time_zone: Mapped[str | None] = mapped_column(String, nullable=True)
    location_icon: Mapped[str | None] = mapped_column(String, nullable=True)

    utility_location_id: Mapped[int | None] = mapped_column(nullable=True, index=True)
    location_code_type: Mapped[str | None] = mapped_column(String, nullable=True)
    country_flag: Mapped[str | None] = mapped_column(String, nullable=True)
    data_source: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_type: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_id: Mapped[int | None] = mapped_column(nullable=True)
    data_source_id: Mapped[str | None] = mapped_column(String, nullable=True)
    location_code: Mapped[str | None] = mapped_column(String, nullable=True)
    ascii_name: Mapped[str | None] = mapped_column(String, nullable=True)
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id"), nullable=True, index=True)
    tenant_entity_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)
    cluster_type: Mapped[str | None] = mapped_column(String, nullable=True)
    cluster_location_types: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    # =========================== Relationships =========================

    continent: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.continent_id]",
        backref="continent_children"
    )
    country: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.country_id]",
        backref="country_children"
    )
    region: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.region_id]",
        backref="region_children"
    )
    sub_region: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.sub_region_id]",
        backref="sub_region_children"
    )
    locality: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.locality_id]",
        backref="locality_children"
    )
    sub_locality: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.sub_locality_id]",
        backref="sub_locality_children"
    )
    city: Mapped["TenantLocation"] = relationship(
        remote_side="TenantLocation.id",
        foreign_keys="[TenantLocation.city_id]",
        backref="city_children"
    )
    tenant: Mapped["Tenant"] = relationship(foreign_keys=[tenant_id])

    def __repr__(self) -> str:
        return f"<TenantLocation(id={self.id}, name={self.name}, type={self.type}, display_name={self.display_name})>"

    @validates("type")
    def validate_type(self, key: str, value: str) -> str:
        if value not in LocationType._value2member_map_:
            raise ValueError(f"Invalid location type: {value}")
        return value

    @validates("facility_type")
    def validate_facility_type(self, key: str, value: str | None) -> str | None:
        if self.type == LocationType.FACILITY.value and value is None:
            raise ValueError("Facility type must be provided for facility locations.")
        if value is not None and value not in LocationFacilityType._value2member_map_:
            raise ValueError(f"Invalid facility type: {value} for location type: {self.type}")
        return value
