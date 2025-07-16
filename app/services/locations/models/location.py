from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.extensions.base_model_mixin import UtilityDbBaseModel


class Location(UtilityDbBaseModel):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True)

    name = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    type = Column(String, nullable=False, index=True)
    facility_type = Column(String, nullable=True, index=True)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    country_code = Column(String, nullable=True)
    mobile_country_code = Column(String, nullable=True)

    continent_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    country_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    region_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    sub_region_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    locality_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    sub_locality_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)
    city_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)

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

    continent = relationship("Location", remote_side="Location.id", foreign_keys="Location.continent_id",
                             backref="continent_children")
    country = relationship("Location", remote_side="Location.id", foreign_keys="Location.country_id",
                           backref="country_children")
    region = relationship("Location", remote_side="Location.id", foreign_keys="Location.region_id",
                          backref="region_children")
    sub_region = relationship("Location", remote_side="Location.id", foreign_keys="Location.sub_region_id",
                              backref="sub_region_children")
    city = relationship("Location", remote_side="Location.id", foreign_keys="Location.city_id", backref="city_children")

    locality = relationship("Location", remote_side="Location.id", foreign_keys="Location.locality_id",
                            backref="locality_children")

    sub_locality = relationship("Location", remote_side="Location.id", foreign_keys="Location.sub_locality_id",
                                backref="sub_locality_children")
