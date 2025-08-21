from sqlalchemy import ARRAY, Column, Float, Integer, String
from sqlalchemy.orm import validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.container_enums import TenantContainerState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantContainer(PrimaryDbBaseModel):
    __tablename__ = "tenant_containers"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    container_size = Column(String, nullable=False)
    container_type = Column(String, nullable=False)
    description = Column(String, nullable=True)
    cargo_type = Column(String, nullable=False, index=True)
    iso_code = Column(String, nullable=False)
    iso_code_group = Column(String, nullable=False)
    common_short_codes = Column(String)
    internal_length_in_meters = Column(Float)
    internal_width_in_meters = Column(Float)
    internal_height_in_meters = Column(Float)
    cubic_capacity_in_cubic_meters = Column(Float)
    tare_weight_in_kgs = Column(Float)
    payload_capacity_in_kgs = Column(Float)
    applicable_services = Column(ARRAY(String))
    image_url = Column(String, nullable=True)
    state = Column(String, nullable=False, index=True)
    default_short_code = Column(String, nullable=True)
    utility_container_id = Column(Integer, nullable=True, index=True)

    def __repr__(self):
        return (f"<TenantContainer(id={self.id}, name={self.name}, container_size={self.container_size}, "
                f"container_type={self.container_type}, description={self.description}, "
                f"cargo_type={self.cargo_type}, iso_code={self.iso_code}, "
                f"iso_code_group={self.iso_code_group}, common_short_codes={self.common_short_codes}, "
                f"internal_length_in_meters={self.internal_length_in_meters}, "
                f"internal_width_in_meters={self.internal_width_in_meters}, "
                f"internal_height_in_meters={self.internal_height_in_meters}, "
                f"cubic_capacity_in_cubic_meters={self.cubic_capacity_in_cubic_meters}, "
                f"tare_weight_in_kgs={self.tare_weight_in_kgs}, "
                f"payload_capacity_in_kgs={self.payload_capacity_in_kgs}, "
                f"applicable_services={self.applicable_services}, image_url={self.image_url}, "
                f"state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantContainerState._value2member_map_:
            raise ValueError("Invalid state value")
        return value

    @validates("applicable_services")
    def validate_applicable_services(self, key, value):
        for service in value:
            if service not in ServiceType._value2member_map_:
                raise ValueError(f"Invalid service type: {service}")
        return value
