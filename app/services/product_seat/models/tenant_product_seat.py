import enum

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class ProductSeatState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantProductSeat(PrimaryDbBaseModel):
    __tablename__ = "tenant_product_seats"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False)
    oh_product_seat_id: Mapped[int] = mapped_column(nullable=False, unique=True, index=True)

    def __repr__(self):
        return (
            f"<TenantProductSeat(id={self.id}, name={self.name}, description={self.description}, "
            f"oh_product_seat_id={self.oh_product_seat_id}, state={self.state})>"
        )

    @validates('state')
    def validate_state(self, key: str, value: str) -> str:
        if value not in {e.value for e in ProductSeatState}:
            raise AppValidationError(f"Invalid state: {value}")
        return value
