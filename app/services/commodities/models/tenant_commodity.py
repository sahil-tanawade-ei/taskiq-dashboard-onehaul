from sqlalchemy import Boolean, Index, Integer, String, text, ARRAY, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship

from app.constants.enums.commodity_enums import TenantCommodityState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCommodity(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code_type: Mapped[str] = mapped_column(String, nullable=False)
    code_source: Mapped[str] = mapped_column(String, nullable=False)
    section: Mapped[str | None] = mapped_column(String)
    chapter: Mapped[str | None] = mapped_column(String)
    heading: Mapped[str | None] = mapped_column(String)
    sub_heading: Mapped[str | None] = mapped_column(String)
    code: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    is_potential_dg: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    un_number: Mapped[str | None] = mapped_column(String, nullable=True)
    na_number: Mapped[str | None] = mapped_column(String, nullable=True)
    dg_class: Mapped[str | None] = mapped_column(String, nullable=True)
    dg_subclass: Mapped[str | None] = mapped_column(String, nullable=True)
    packing_type: Mapped[str | None] = mapped_column(String, nullable=True)
    cargo_type: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=[], nullable = True)
    utility_commodity_id: Mapped[int | None] = mapped_column(Integer, index=True)
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id"), nullable=True, index=True)
    tenant_entity_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    services_mapped: Mapped[list[String] | None] = mapped_column(ARRAY(String), nullable=True)

    # =========================== Relationships =========================
    tenant: Mapped["Tenant"] = relationship("Tenant", foreign_keys=[tenant_id])
    tenant_entity: Mapped["TenantEntity"] = relationship("TenantEntity", foreign_keys=[tenant_entity_id])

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
