from sqlalchemy import Column, Integer, ForeignKey, String, Float
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import validates, Relationship
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType, SeaFclFreightRateValidityBasis, \
    SeaFclFreightRatePaymentTerm, SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRate(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rates"

    id = Column(Integer, primary_key=True)
    serial_id = Column(Integer, nullable=False, index=True)
    rate_detail_id = Column(Integer, ForeignKey("rate_details.id"), nullable=False, index=True)
    movement_type = Column(String, nullable=False, index=True)
    movement_via_location_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True, index=True)

    # ========== origin locations ==========
    origin_location_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=False, index=True)
    origin_transportation_mode_leg1 = Column(String, nullable=False, index=True)
    pol_location_id1 = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True)
    origin_transportation_mode_leg2 = Column(String, nullable=True, index=True)
    pol_location_id2 = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True)

    # ========== destination locations ==========
    pod_location_id1 = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg2 = Column(String, nullable=True, index=True)
    pod_location_id2 = Column(Integer, ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg1 = Column(String, nullable=False, index=True)
    destination_location_id = Column(Integer, ForeignKey("tenant_locations.id"), nullable=False, index=True)

    # ========== other fields ==========
    operator_id = Column(Integer, ForeignKey("tenant_operators.id"), nullable=False, index=True)
    commodity_id = Column(Integer, ForeignKey("tenant_commodities.id"), nullable=False, index=True)
    container_id = Column(Integer, ForeignKey("tenant_containers.id"), nullable=False, index=True)
    trade_type = Column(String, nullable=False, index=True)

    version_number = Column(Float, nullable=False)
    validity_start_date = Column(Integer, nullable=False)
    validity_end_date = Column(Integer, nullable=False)
    validity_basis = Column(String, nullable=False)
    payment_term = Column(String, nullable=False, index=True)

    origin_free_days = Column(JSONB, nullable=True)
    destination_free_days = Column(JSONB, nullable=True)

    state = Column(String, nullable=False, index=True)

    # ========== Relationships ==========
    origin_location = Relationship("TenantLocation", foreign_keys="origin_location_id")
    pol_location1 = Relationship("TenantLocation", foreign_keys="pol_location_id1")
    pol_location2 = Relationship("TenantLocation", foreign_keys="pol_location_id2")
    pod_location1 = Relationship("TenantLocation", foreign_keys="pod_location_id1")
    pod_location2 = Relationship("TenantLocation", foreign_keys="pod_location_id2")
    destination_location = Relationship("TenantLocation", foreign_keys="destination_location_id")
    operator = Relationship("TenantOperator", foreign_keys="operator_id")
    commodity = Relationship("TenantCommodity", foreign_keys="commodity_id")
    container = Relationship("TenantContainer", foreign_keys="container_id")

    def __repr__(self):
        return (f"<SeaFclFreightRate(id={self.id}, serial_id={self.serial_id}, "
                f"rate_detail_id={self.rate_detail_id}, movement_type={self.movement_type}, "
                f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
                f"commodity_id={self.commodity_id}, container_id={self.container_id}, "
                f"trade_type={self.trade_type}, state={self.state})>")

    @validates("movement_type")
    def validate_movement_type(self, key, value):
        if value not in SeaFclFreightRateMovementType._value2member_map_:
            raise AppValidationError(f"Movement type {value} is not valid")
        return value

    @validates("trade_type")
    def validate_trade_type(self, key, value):
        if value not in TradeType._value2member_map_:
            raise AppValidationError(f"Trade type {value} is not valid")
        return value

    @validates("validity_basis")
    def validate_validity_basis(self, key, value):
        if value not in SeaFclFreightRateValidityBasis._value2member_map_:
            raise AppValidationError(f"Validity basis {value} is not valid")
        return value

    @validates("payment_term")
    def validate_payment_term(self, key, value):
        if value not in SeaFclFreightRatePaymentTerm._value2member_map_:
            raise AppValidationError(f"Payment term {value} is not valid")
        return value

    @validates("state")
    def validate_state(self, key, value):
        if value not in SeaFclFreightRateState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("origin_location_id", "destination_location_id")
    def validate_location_id(self, key, value):
        if self.origin_location_id == self.destination_location_id:
            raise AppValidationError("Origin and destination locations cannot be the same.")
        return value

    @validates("pol_location_id1", "pol_location_id2", "pod_location_id1", "pod_location_id2")
    def validate_port_location_id(self, key, value):
        if value is not None and value == self.origin_location_id:
            raise AppValidationError(f"{key} cannot be the same as origin location.")
        if value is not None and value == self.destination_location_id:
            raise AppValidationError(f"{key} cannot be the same as destination location.")
        return value
