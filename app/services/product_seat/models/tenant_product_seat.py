from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantProductSeat(PrimaryDbBaseModel):
    __tablename__ = "tenant_product_seats"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)

    seat_mappings: Mapped[list["TenantProductSeatMapping"]] = relationship(back_populates="tenant_product_seat", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<TenantProductSeat(id={self.id}, name='{self.name}')>"
