from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from typing import TYPE_CHECKING

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import TenantUserFunctionalMappingState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

if TYPE_CHECKING:
    from app.services.tenant.models.tenant_entity import TenantEntity
    from app.services.tenant.models.tenant_user import TenantUser
    from app.services.tenant.models.tenant_entity_branch import TenantEntityBranch
    from app.services.tenant.models.tenant_product_unit import TenantProductUnit


class TenantUserFunctionalMapping(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_functional_mappings"

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    tenant_user_id: Mapped[int] = mapped_column(ForeignKey("tenant_users.id"), nullable=False, index=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)

    platform_mode: Mapped[str] = mapped_column(nullable=False)
    state: Mapped[str] = mapped_column(nullable=False, index=True)
    tenant_entity_branch_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entity_branches.id"), nullable=True, index=True)
    tenant_product_unit_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_product_units.id"), nullable=True, index=True)

    tenant: Mapped["Tenant"] = relationship(
        "Tenant", back_populates="tenant_user_functional_mappings"
    )

    tenant_entity: Mapped["TenantEntity"] = relationship(
        "TenantEntity", back_populates="tenant_user_functional_mappings"
    )
    tenant_user: Mapped["TenantUser"] = relationship(
        "TenantUser", back_populates="tenant_user_functional_mappings"
    )
    tenant_entity_branch: Mapped["TenantEntityBranch | None"] = relationship(
        "TenantEntityBranch", back_populates="tenant_user_functional_mappings"
    )
    tenant_product_unit: Mapped["TenantProductUnit | None"] = relationship(
        "TenantProductUnit"
    )

    def __repr__(self) -> str:
        return (f"<TenantUserFunctionalMapping(id={self.id}, tenant_entity_id={self.tenant_entity_id}, "
                f"tenant_user_id={self.tenant_user_id}, platform_mode={self.platform_mode}, state={self.state})>")

    @validates("platform_mode")
    def validate_platform_mode(self, key: str, value: str) -> str:
        if value not in PlatformModes._value2member_map_:
            raise AppValidationError(f"Invalid platform mode: {value}")
        return value

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        if value not in TenantUserFunctionalMappingState._value2member_map_:
            raise AppValidationError(f"Invalid state: {value}")
        return value
