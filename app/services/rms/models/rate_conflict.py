from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.rms_enums import RateConflictConflictType, RateConflictResourceType
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateConflict(PrimaryDbBaseModel):
    __tablename__ = "rate_conflicts"

    id: Mapped[int] = mapped_column(primary_key=True)
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    resource_id: Mapped[int] = mapped_column(index=True, nullable=False)
    resource_type: Mapped[int] = mapped_column(index=True, nullable=False)
    conflicted_resource_id: Mapped[int] = mapped_column(index=True, nullable=False)
    conflict_type: Mapped[str] = mapped_column(index=True, nullable=False)
    resolved: Mapped[bool] = mapped_column(nullable=False, default=False, index=True)
    accepted_resource_id: Mapped[int | None] = mapped_column(index=True, nullable=True)

    # ========== Relationships ==========
    rate_detail: Mapped["RateDetail"] = relationship()

    def __repr__(self) -> str:
        return (
            f"<RateConflict(id={self.id}, rate_detail_id={self.rate_detail_id}, resource_id={self.resource_id}, "
            f"resource_type={self.resource_type}, conflicted_resource_id={self.conflicted_resource_id}, "
            f"conflict_type={self.conflict_type}, resolved={self.resolved}, "
            f"accepted_resource_id={self.accepted_resource_id})>"
        )

    @validates("resource_type")
    def validate_resource_type(self, key, value: int) -> int:

        if value not in RateConflictResourceType._value2member_map_:
            raise AppValidationError(details={"resource_type": f"Resource type {value} is not valid"})
        return value

    @validates("conflict_type")
    def validate_conflict_type(self, key, value: str) -> str:
        if value not in RateConflictConflictType._value2member_map_:
            raise AppValidationError(details={"conflict_type": f"Conflict type {value} is not valid"})
        return value
