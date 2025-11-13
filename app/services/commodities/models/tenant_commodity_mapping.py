from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCommodityMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodity_mappings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_commodity_group_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodity_groups.id"), nullable=False,
                                                           index=True)
    parent_tenant_commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=True,
                                                            index=True)
    child_tenant_commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=False,
                                                           index=True)
    state: Mapped[str] = mapped_column(String, nullable=False)
    display_state: Mapped[str] = mapped_column(String, nullable=False,
                                               default=TenantCommodityMappingSelectionState.UNSELECTED.value)

    # =========================== Relationships =========================

    tenant_commodity_group: Mapped["TenantCommodityGroups"] = relationship(foreign_keys=[tenant_commodity_group_id])
    parent_tenant_commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[parent_tenant_commodity_id])
    child_tenant_commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[child_tenant_commodity_id])

    def __repr__(self) -> str:
        return (
            f"<TenantCommodityMappings(id={self.id}, tenant_commodity_group_id={self.tenant_commodity_group_id}, "
            f"parent_tenant_commodity_id={self.parent_tenant_commodity_id}, child_tenant_commodity_id={self.child_tenant_commodity_id}, "
            f"state={self.state}, display_state={self.display_state})>"
        )
