from sqlalchemy import ARRAY, Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.margin_enums import (
    MarginApplicability,
    MarginState,
    MarginType,
    ServiceType,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Margin(PrimaryDbBaseModel):
    __tablename__ = "margins"

    id: Mapped[int] = mapped_column(primary_key=True)
    service_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    margin_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    margin_applicability: Mapped[str] = mapped_column(String, nullable=False, index=True)
    rate_owning_tenant_entity_ids: Mapped[list[int]] = mapped_column(ARRAY(Integer), nullable=False)
    rate_type: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    added_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    all_entities_selected: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")

    # Relationships
    margin_attributes: Mapped[list["MarginAttribute"]] = relationship("MarginAttribute", back_populates="margin")
    added_by_user: Mapped["User"] = relationship(foreign_keys=[added_by_user_id])

    def __repr__(self) -> str:
        return (
            f"<Margin(id={self.id}, service_type='{self.service_type}', "
            f"margin_type='{self.margin_type}', margin_applicability='{self.margin_applicability}', "
            f"state='{self.state}, rate_type='{self.rate_type}')>"
            f"rate_owning_tenant_entity_ids='{self.rate_owning_tenant_entity_ids}')>"
            f"added_by_user_id='{self.added_by_user_id}')>"
        )

    @validates("service_type")
    def validate_service_type(self, key, value: str) -> str:
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(f"Service type {value} is not valid")
        return value

    @validates("margin_type")
    def validate_margin_type(self, key, value: str) -> str:
        if value not in MarginType._value2member_map_:
            raise AppValidationError(f"Margin type {value} is not valid")
        return value

    @validates("margin_applicability")
    def validate_margin_applicability(self, key, value: str) -> str:
        if value not in MarginApplicability._value2member_map_:
            raise AppValidationError(f"Margin applicability {value} is not valid")
        return value

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in MarginState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("added_by_user_id")
    def validate_added_by_user_id(self, key, value: int) -> int:
        if value is None or value == 0:
            raise AppValidationError("added_by_user_id is required")
        return value

    @validates("rate_owning_tenant_entity_ids")
    def validate_rate_owning_tenant_entity_ids(self, key, value: list[int]) -> list[int]:
        if self.margin_type == MarginType.GENERAL.value and len(value) == 0:
            raise AppValidationError("rate_owning_tenant_entity_ids is required for general margin type")

        if self.margin_type == MarginType.GENERAL.value and len(value) > 1:
            raise AppValidationError("rate_owning_tenant_entity_ids must contain only one entity for general margin type")
        return value

    @validates("all_entities_selected")
    def validate_all_entities_selected(self, key, value: bool) -> bool:
        if self.margin_type == MarginType.GENERAL.value and value:
            raise AppValidationError("all_entities_selected must be false for general margin type")
        return value
