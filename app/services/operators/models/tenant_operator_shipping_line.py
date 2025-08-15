from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantOperatorShippingLine(PrimaryDbBaseModel):
    __tablename__ = "tenant_operator_shipping_lines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False)
    scac_code: Mapped[str | None] = mapped_column(String, nullable=True)
    smdg_code: Mapped[str | None] = mapped_column(String, nullable=True)
    is_nvocc: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_primary_vocc: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    tracking_link: Mapped[str | None] = mapped_column(String, nullable=True)
    schedules_link: Mapped[str | None] = mapped_column(String, nullable=True)
    local_charges_link: Mapped[str | None] = mapped_column(String, nullable=True)
    utility_operator_shipping_line_id: Mapped[int | None] = mapped_column(
        Integer, nullable=True, index=True
    )

    operator: Mapped["TenantOperator"] = relationship(
        "TenantOperator", back_populates="shipping_line"
    )

    def __repr__(self) -> str:
        return f"<TenantOperatorShippingLine(id={self.id}, operator_id={self.operator_id}, scac_code={self.scac_code})>"
