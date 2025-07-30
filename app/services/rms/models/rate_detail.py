from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import validates, relationship
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateDetailState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateDetail(PrimaryDbBaseModel):
    __tablename__ = "rate_details"

    id = Column(Integer, primary_key=True)
    rate_addition_mode = Column(String, nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    organization_user_id = Column(Integer, ForeignKey("organization_users.id"), nullable=False, index=True)
    rate_source = Column(String, nullable=False, index=True)
    rate_source_id = Column(String, nullable=False, index=True)
    source_valid_from = Column(DateTime(timezone=True), nullable=True)
    source_valid_to = Column(DateTime(timezone=True), nullable=True)
    procuring_entity_id = Column(Integer, ForeignKey("tenant_entities.id"), nullable=False, index=True)
    procured_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    added_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    owning_entity_id = Column(Integer, ForeignKey("tenant_entities.id"), nullable=True, index=True)
    remarks = Column(String, nullable=True)
    primary_service = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False, index=True)

    # ========== Relationships ==========
    service_provider = relationship("Organization")
    procuring_entity = relationship("TenantEntity", foreign_keys="procuring_entity_id")
    procured_by_user = relationship("User", foreign_keys="procured_by_user_id")
    added_by_user = relationship("User", foreign_keys="added_by_user_id")
    owning_entity = relationship("TenantEntity", foreign_keys="owning_entity_id")
    rate_documents = relationship("RateDocument", back_populates="rate_detail")

    def __repr__(self):
        return (f"<RateDetails(id={self.id}, serial_id={self.serial_id}, "
                f"rate_addition_mode={self.rate_addition_mode}, organization_id={self.organization_id}, "
                f"organization_user_id={self.organization_user_id}, rate_source={self.rate_source}, "
                f"rate_source_id={self.rate_source_id}, source_valid_from={self.source_valid_from}, "
                f"source_valid_to={self.source_valid_to}, procuring_entity_id={self.procuring_entity_id}, "
                f"procured_by_user_id={self.procured_by_user_id}, added_by_user_id={self.added_by_user_id}, "
                f"remarks={self.remarks}, primary_service={self.primary_service})>")

    @validates("state")
    def validate_state(self, key, value):
        valid_states = RateDetailState._value2member_map_
        if value not in valid_states:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("primary_service")
    def validate_primary_service(self, key, value):
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(f"Primary service {value} is not valid")
        return value
