from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.tenant_enums import TenantUserPreferenceState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantUserPreference(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_preferences"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_user_id: Mapped[int] = mapped_column(ForeignKey("tenant_users.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True)
    applicability: Mapped[str] = mapped_column(nullable=True)
    preference_type: Mapped[str] = mapped_column(nullable=False)
    default_value: Mapped[str] = mapped_column(nullable=True)
    state: Mapped[str] = mapped_column(nullable=False, default=TenantUserPreferenceState.ACTIVE.value)
    tenant_entity: Mapped["TenantEntity"] = relationship("TenantEntity")

    # Relationships

    tenant_user: Mapped["TenantUser"] = relationship(
        "TenantUser", back_populates="tenant_user_preferences"
    )
