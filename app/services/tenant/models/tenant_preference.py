from sqlalchemy import JSON, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.tenant_enums import TenantPreferenceState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantPreference(PrimaryDbBaseModel):
    __tablename__ = "tenant_preferences"
    __table_args__ = (
        UniqueConstraint('tenant_id', 'preference_type', name='uq_tenant_preferences_tenant_id_preference_type'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    preference_type: Mapped[str] = mapped_column(String, nullable=False)
    data: Mapped[dict] = mapped_column(JSON, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, default=TenantPreferenceState.ACTIVE.value)

    # Relationships

    tenant: Mapped["Tenant"] = relationship(
        "Tenant", back_populates="tenant_preferences"
    )

    def __repr__(self):
        return f"<TenantPreference(id={self.id}, preference_type={self.preference_type}, data={self.data} state={self.state})>"
