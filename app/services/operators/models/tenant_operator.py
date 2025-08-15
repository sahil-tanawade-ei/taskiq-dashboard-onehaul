from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.operator_enums import OperatorState, OperatorType

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantOperator(PrimaryDbBaseModel):
    __tablename__ = "tenant_operators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    abbreviation: Mapped[str | None] = mapped_column(String, nullable=True)
    parent_company: Mapped[str | None] = mapped_column(String, nullable=True)
    website_link: Mapped[str | None] = mapped_column(String, nullable=True)
    logo: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False)
    utility_operator_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    shipping_line: Mapped[list["TenantOperatorShippingLine"]] = relationship(
        "OperatorShippingLine",
        back_populates="operator",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<TenantOperator(id={self.id}, name={self.name}, type={self.type}, state={self.state})>"

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in OperatorState._value2member_map_:
            raise ValueError(f"Invalid state value: {value}")
        return value

    @validates("type")
    def validate_type(self, key, value: str) -> str:
        if value not in OperatorType._value2member_map_:
            raise ValueError(f"Invalid operator type: {value}")
        return value
