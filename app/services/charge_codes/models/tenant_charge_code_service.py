from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.charge_code_enums import ServiceChargeType, TenantChargeCodeServiceState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantChargeCodeService(PrimaryDbBaseModel):
    __tablename__ = "tenant_charge_code_services"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_charge_code_id: Mapped[int] = mapped_column(ForeignKey("tenant_charge_codes.id"), nullable=False, index=True)
    service_type: Mapped[str] = mapped_column(String, nullable=False)
    service_charge_type: Mapped[str] = mapped_column(String, nullable=True)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    utility_charge_code_service_id: Mapped[int] = mapped_column(Integer, nullable=True, index=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    applicability: Mapped[str] = mapped_column(String, nullable=True)

    #####relationship

    tenant_charge_code: Mapped["TenantChargeCode"] = relationship("TenantChargeCode", back_populates="services")

    def __repr__(self) -> str:
        return (
            f"<TenantChargeCodeService("
            f"id={self.id}, "
            f"tenant_charge_code_id={self.tenant_charge_code_id}, "
            f"service_type='{self.service_type}', "
            f"service_charge_type='{self.service_charge_type}', "
            f"is_mandatory={self.is_mandatory}, "
            f"state='{self.state}', "
            f"applicability='{self.applicability}', "
            f"utility_charge_code_service_id={self.utility_charge_code_service_id}"
            f")>"
        )

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantChargeCodeServiceState._value2member_map_:
            raise AppValidationError("Invalid state value")
        return value

    @validates("service_charge_type")
    def validate_applicability(self, key, value):
        if value not in ServiceChargeType._value2member_map_:
            raise AppValidationError("Invalid applicability value")
        return value

    @validates("service_type")
    def validate_service_type(self, key, value):
        if value not in ServiceType._value2member_map_:
            raise AppValidationError("Invalid service type value")
        return value
