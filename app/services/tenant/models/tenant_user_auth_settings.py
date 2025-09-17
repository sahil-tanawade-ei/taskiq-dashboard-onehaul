from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.tenant_enums import (
    TenantUserAuthSettingState,
    TenantUserAuthSettingTotpState,
)
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantUserAuthSetting(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_auth_settings"
    __table_args__ = (
        UniqueConstraint('tenant_user_id', 'tenant_id', name='uix_tenant_user_auth_setting_tenant_user_tenant'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    tenant_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    tenant_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )

    totp_state: Mapped[str] = mapped_column(
        nullable=False, default=TenantUserAuthSettingTotpState.PENDING.value
    )

    state: Mapped[str] = mapped_column(String, default=TenantUserAuthSettingState.ACTIVE.value)

    is_totp_mandatory: Mapped[bool] = mapped_column(default=False, nullable=True)

    is_totp_exempted: Mapped[bool] = mapped_column(default=False, nullable=True)

    totp_secret: Mapped[str | None] = mapped_column(
        String, nullable=True
    )

    # ========== Relationships ==========

    tenant_user: Mapped["TenantUser"] = relationship(back_populates="auth_settings")
    tenant: Mapped["Tenant"] = relationship(back_populates="auth_settings")

    def __repr__(self) -> str:
        return (
            f"<TenantUserAuthSetting("
            f"id={self.id}, "
            f"tenant_user_id={self.tenant_user_id}, "
            f"tenant_id={self.tenant_id}, "
            f"totp_state='{self.totp_state}', "
            f"totp_secret='{self.totp_secret}')>"
        )
