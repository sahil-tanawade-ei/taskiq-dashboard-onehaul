from sqlalchemy import ARRAY, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCommodityGroups(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodity_groups"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=True)
    tenant_commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=True, index=True)
    services_mapped: Mapped[list[String] | None] = mapped_column(ARRAY(String), nullable=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    added_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    tenant_id: Mapped[int | None] = mapped_column(ForeignKey("tenants.id"), nullable=True, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False)
    
    # =========================== Relationships =========================

    tenant_commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[tenant_commodity_id])
    added_by_user: Mapped["User"] = relationship(foreign_keys=[added_by_user_id])
    tenant: Mapped["Tenant"] = relationship(foreign_keys=[tenant_id])
    tenant_entity: Mapped["TenantEntity"] = relationship(foreign_keys=[tenant_entity_id])


    def __repr__(self) -> str:
        return (
            f"<TenantCommodityGroups(id={self.id}, tenant_commodity_id={self.tenant_commodity_id}, name={self.name},"
            f"services_mapped={self.services_mapped},"
            f"tenant_id={self.tenant_id}, tenant_entity_id={self.tenant_entity_id},"
            f"description={self.description}, tags={self.tags}, added_by_user_id={self.added_by_user_id}), state={self.state}>"
        )
