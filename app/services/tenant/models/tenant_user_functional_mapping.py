from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantUserFunctionalMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_functional_mappings"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False)
    tenant_user_id: Mapped[int] = mapped_column(ForeignKey("tenant_users.id"), nullable=False)
    platform_mode: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str] = mapped_column(String(50), default="active", nullable=False, index=True)

    tenant_entity: Mapped["TenantEntity"] = relationship(
        "TenantEntity", back_populates="tenant_user_functional_mappings"
    )
    tenant_user: Mapped["TenantUser"] = relationship(
        "TenantUser", back_populates="tenant_user_functional_mappings"
    )

    def __repr__(self) -> str:
        return (
            f"<TenantUserFunctionalMapping("
            f"id={self.id}, "
            f"tenant_entity_id={self.tenant_entity_id}, "
            f"tenant_user_id={self.tenant_user_id}, "
            f"platform_mode='{self.platform_mode}', "
            f"state='{self.state}'"
            f")>"
        )
