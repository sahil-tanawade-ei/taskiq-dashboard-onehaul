from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy import String, Boolean, ForeignKey, Integer

from app.extensions.base_model_mixin import PrimaryDbBaseModel

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState, ServiceChargeType
from utility_app.constants.enums.global_enums import ServiceType
class TenantChargeCodeService(PrimaryDbBaseModel):
    __tablename__ = "tenant_charge_code_services"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_charge_code_id: Mapped[int] = mapped_column(ForeignKey("tenant_charge_codes.id"), nullable=False)
    service_type: Mapped[str] = mapped_column(String, nullable=False)
    service_charge_type: Mapped[str] = mapped_column(String, nullable=False)
    service_charge_tag: Mapped[str] = mapped_column(String, nullable=True)
    is_default_service_charge: Mapped[bool] = mapped_column(Boolean, default=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=False)
    state: Mapped[str] = mapped_column(String, nullable=False)
    utility_charge_code_service_id: Mapped[int] = mapped_column(Integer, nullable=True)

    tenant_charge_code: Mapped["TenantChargeCode"] = relationship("TenantChargeCode", back_populates="services")

    def __repr__(self) -> str:
        return (
            f"<ChargeCodeService(id={self.id}, tenant_charge_code_id={self.tenant_charge_code_id}, "
            f"service_type='{self.service_type}', service_charge_type='{self.service_charge_type}', "
            f"service_charge_tag='{self.service_charge_tag}', "
            f"is_default_service_charge={self.is_default_service_charge})>"
        )

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantChargeCodeServiceState._value2member_map_:
            raise ValueError("Invalid state value")
        return value

    @validates("service_charge_type")
    def validate_applicability(self, key, value):
        if value not in ServiceChargeType._value2member_map_:
            raise ValueError("Invalid applicability value")
        return value

    @validates("service_type")
    def validate_service_type(self, key, value):
        if value not in ServiceType._value2member_map_:
            raise ValueError("Invalid service type value")
        return value
