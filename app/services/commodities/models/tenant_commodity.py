from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy import Boolean, Integer, String, Index, text

from app.constants.enums.commodity_enums import TenantCommodityState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCommodity(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    code_type: Mapped[str | None] = mapped_column(String)
    code_source: Mapped[str | None] = mapped_column(String)
    section: Mapped[str | None] = mapped_column(String, index=True)
    chapter: Mapped[str | None] = mapped_column(String, index=True)
    heading: Mapped[str | None] = mapped_column(String, index=True)
    sub_heading: Mapped[str | None] = mapped_column(String, index=True)
    code: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String)
    is_potential_dg: Mapped[bool | None] = mapped_column(Boolean)
    un_number: Mapped[str | None] = mapped_column(String)
    na_number: Mapped[str | None] = mapped_column(String)
    dg_class: Mapped[str | None] = mapped_column(String)
    dg_subclass: Mapped[str | None] = mapped_column(String)
    packing_type: Mapped[str | None] = mapped_column(String)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    utility_commodity_id: Mapped[int | None] = mapped_column(Integer, index=True)

    __table_args__ = (
        Index(
            "ix_tenant_commodities_description_gin",
            text("lower(description) gin_trgm_ops"),
            postgresql_using="gin"
        ),
    )

    def __repr__(self) -> str:
        return f"<TenantCommodity(id={self.id}, code={self.code}, state={self.state})>"

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        if value not in TenantCommodityState._value2member_map_:
            raise ValueError(f"Invalid state value: {value}")
        return value
