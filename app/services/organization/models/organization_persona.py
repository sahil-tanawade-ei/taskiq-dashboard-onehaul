from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.organization_enums import (
    OrganizationActivationState,
    OrganizationKycState,
    OrganizationPersonaState,
    OrganizationPersonaType,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

# Import TenantEntity to ensure it's registered in SQLAlchemy's registry
# before OrganizationPersona relationships are resolved. This avoids forward reference errors.
from app.services.tenant.models.tenant_entity import TenantEntity  # noqa: F401


class OrganizationPersona(PrimaryDbBaseModel):
    __tablename__ = "organization_personas"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    persona_type: Mapped[str] = mapped_column(String, nullable=False, index=True)    
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)
    business_name: Mapped[str | None] = mapped_column(String, nullable=True)
    business_type: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, default=OrganizationPersonaState.ACTIVE.value, nullable=False, index=True)
    display_id: Mapped[str] = mapped_column(String, nullable=False, index=True, unique=True)
    kyc_state: Mapped[str] = mapped_column(String, default=OrganizationKycState.PENDING.value, nullable=False, index=True)
    activation_state: Mapped[str] = mapped_column(String, default=OrganizationActivationState.PENDING.value, nullable=False, index=True)
    added_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    blocked_reason: Mapped[str | None] = mapped_column(String, nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="organization_personas")
    tenant_entity: Mapped["TenantEntity | None"] = relationship("TenantEntity", foreign_keys=[tenant_entity_id])
    organization_users: Mapped[list["OrganizationUser"]] = relationship(
        "OrganizationUser", back_populates="organization_persona"
    )
    organization_stakeholders: Mapped[list["OrganizationStakeholder"]] = relationship(
        "OrganizationStakeholder", back_populates="organization_persona"
    )

    __table_args__ = (
        UniqueConstraint('organization_id', 'persona_type', name='uq_organization_persona_unique'),
    )

    # To do this later
    # __table_args__ = (
    #     UniqueConstraint('organization_id', 'persona', 'tenant_entity_id', name='uq_organization_persona_tenant_entity_unique'),
    # )

    def __repr__(self) -> str:
        return (
            f"<OrganizationPersona(id={self.id}, organization_id={self.organization_id}, "
            f"persona_type={self.persona_type}, tenant_entity_id={self.tenant_entity_id}, state={self.state})>"
        )

    @validates("persona_type")
    def validate_persona_type(self, _key, value: str) -> str:
        if value not in OrganizationPersonaType._value2member_map_:
            raise AppValidationError(f"Invalid persona type {value}")
        return value

    @validates("state")
    def validate_state(self, _key, value: str) -> str:
        if value not in OrganizationPersonaState._value2member_map_:
            raise AppValidationError(f"Invalid state {value}")
        return value
