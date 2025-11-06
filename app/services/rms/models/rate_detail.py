from datetime import datetime

from dateutil.parser.isoparser import isoparse
from sqlalchemy import DateTime, ForeignKey, String, event
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateDetailState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateDetail(PrimaryDbBaseModel):
    __tablename__ = "rate_details"

    id: Mapped[int] = mapped_column(primary_key=True)

    rate_addition_mode: Mapped[str] = mapped_column(String, nullable=False, index=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    organization_user_id: Mapped[int] = mapped_column(ForeignKey("organization_users.id"), nullable=False, index=True)
    rate_source: Mapped[str] = mapped_column(String, nullable=False, index=True)
    rate_source_id: Mapped[str] = mapped_column(String, nullable=True, index=True)
    source_valid_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    procuring_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    procured_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    added_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    owning_entity_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    remarks: Mapped[str | None] = mapped_column(String, nullable=True)
    primary_service: Mapped[str] = mapped_column(String, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ========== Relationships ==========
    organization: Mapped["Organization"] = relationship()
    organization_user: Mapped["OrganizationUser"] = relationship(foreign_keys=[organization_user_id])
    procuring_entity: Mapped["TenantEntity"] = relationship(foreign_keys=[procuring_entity_id])
    procured_by_user: Mapped["User"] = relationship(foreign_keys=[procured_by_user_id])
    added_by_user: Mapped["User"] = relationship(foreign_keys=[added_by_user_id])
    owning_entity: Mapped["TenantEntity"] = relationship(foreign_keys=[owning_entity_id])
    rate_documents: Mapped[list["RateDocument"]] = relationship(back_populates="rate_detail")
    sea_fcl_freight_rates: Mapped[list["SeaFclFreightRate"]] = relationship(
        back_populates="rate_detail", cascade="all, delete-orphan"
    )
    rate_one_assist_detail: Mapped["RateOneAssistDetail"] = relationship(
        back_populates="rate_detail", cascade="all, delete-orphan"
    )

    # fixed relationship name to match RateDetailSession and provide explicit back_populates
    rate_detail_sessions: Mapped[list["RateDetailSession"]] = relationship(
        "RateDetailSession", back_populates="rate_detail", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<RateDetails(id={self.id}, "
            f"rate_addition_mode={self.rate_addition_mode}, organization_id={self.organization_id}, "
            f"organization_user_id={self.organization_user_id}, rate_source={self.rate_source}, "
            f"rate_source_id={self.rate_source_id}, source_valid_from={self.source_valid_from}, "
            f"source_valid_to={self.source_valid_to}, procuring_entity_id={self.procuring_entity_id}, "
            f"procured_by_user_id={self.procured_by_user_id}, added_by_user_id={self.added_by_user_id}, "
            f"remarks={self.remarks}, primary_service={self.primary_service})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in RateDetailState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("primary_service")
    def validate_primary_service(self, key, value: str) -> str:
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(f"Primary service {value} is not valid")
        return value


@event.listens_for(RateDetail, "before_insert")
def parse_datetime_fields(mapper, connection, target):
    if isinstance(target.source_valid_from, str):
        target.source_valid_from = isoparse(target.source_valid_from)
    if isinstance(target.source_valid_to, str):
        target.source_valid_to = isoparse(target.source_valid_to)
