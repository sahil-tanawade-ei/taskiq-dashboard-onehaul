from sqlalchemy import Integer, ForeignKey, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingState
from app.extensions.base_model_mixin import PrimaryDbBaseModel



class TenantUserAuthSetting(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_auth_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    tenant_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    tenant_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )

    is_mfa_mandatory: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    mfa_state: Mapped[str] = mapped_column(
        nullable=False, default=TenantUserAuthSettingState.PENDING.value
    )

    mfa_secret: Mapped[str | None] = mapped_column(
        String, nullable=True
    )

    # ========== Relationships ==========

    tenant_user: Mapped["TenantUser"] = relationship(back_populates="auth_settings")
    tenant: Mapped["Tenant"] = relationship(back_populates="auth_settings")
