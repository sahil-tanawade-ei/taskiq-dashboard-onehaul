from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.oh_admin_enums import ResourceFunction, ResourceRoleDataScope
from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantUserRole(PrimaryDbBaseModel):
    __tablename__ = "tenant_user_roles"

    id: Mapped[int] = mapped_column(primary_key=True)

    tenant_user_id: Mapped[int] = mapped_column(ForeignKey("tenant_users.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    platform_mode: Mapped[str] = mapped_column(nullable=False)

    tenant_entity_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_entities.id"), nullable=True, index=True)
    tenant_entity_branch_id: Mapped[int | None] = mapped_column(ForeignKey(
        "tenant_entity_branches.id"), nullable=True, index=True
    )
    tenant_product_unit_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_product_units.id"), nullable=True, index=True
    )
    tenant_product_seat_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_product_seats.id"), nullable=True, index=True
    )

    reporting_manager_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)

    oh_role_id: Mapped[int] = mapped_column(nullable=False)
    data_scope: Mapped[str] = mapped_column(nullable=False, index=True)
    role_function: Mapped[str] = mapped_column(nullable=True, index=True)
    state: Mapped[str] = mapped_column(nullable=False, index=True)

    tenant_product_seat: Mapped["TenantProductSeat"] = relationship(
        "TenantProductSeat",
        foreign_keys=[tenant_product_seat_id]
    )

    def __repr__(self) -> str:
        return (
            f"<TenantUserRole(id={self.id}, tenant_user_id={self.tenant_user_id}, "
            f"user_id={self.user_id}, platform_mode={self.platform_mode}, state={self.state}, "
            f"oh_role_id={self.oh_role_id}, tenant_entity_id={self.tenant_entity_id}, "
            f"tenant_entity_branch_id={self.tenant_entity_branch_id}, "
            f"tenant_product_seat_id={self.tenant_product_seat_id})>"
        )

    @validates("platform_mode")
    def validate_platform_mode(self, key: str, value: str) -> str:
        if value not in {e.value for e in PlatformModes}:
            raise AppValidationError(f"Invalid platform mode: {value}")
        return value

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        if value not in {e.value for e in TenantUserRoleState}:
            raise AppValidationError(f"Invalid state: {value}")
        return value

    @validates("data_scope")
    def validate_data_scope(self, key: str, value: str) -> str:
        if value not in {e.value for e in ResourceRoleDataScope}:
            raise AppValidationError(f"Invalid data scope: {value}")
        return value

    @validates("role_function")
    def validate_role_function(self, key: str, value: str) -> str:
        valid_functions = {e.value for e in ResourceFunction}
        if value and value not in valid_functions:
            raise AppValidationError(f"Invalid role function: {value}")
        return value
