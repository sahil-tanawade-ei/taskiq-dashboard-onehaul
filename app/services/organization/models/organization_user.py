from sqlalchemy import ARRAY, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.organization_enums import OrganizationUserState, WorkScope
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

# Import OrganizationPersona to ensure it's registered in SQLAlchemy's registry
# before OrganizationUser relationships are resolved. This avoids forward reference errors.
# The import is done here to ensure proper initialization order.
from app.services.organization.models.organization_persona import OrganizationPersona  # noqa: F401


class OrganizationUser(PrimaryDbBaseModel):
    __tablename__ = "organization_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, default=OrganizationUserState.ACTIVE.value, nullable=False, index=True)
    work_scope: Mapped[str | None] = mapped_column(String, nullable=True)
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="organization_users")
    organization_persona: Mapped["OrganizationPersona"] = relationship(
        "OrganizationPersona", back_populates="organization_users"
    )
    user: Mapped["User"] = relationship("User")

    __table_args__ = (
        UniqueConstraint(
            'organization_id', 'user_id', 'organization_persona_id',
            name='uq_organization_persona_user_unique'
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<OrganizationUser(id={self.id}, organization_id={self.organization_id}, "
            f"organization_persona_id={self.organization_persona_id}, user_id={self.user_id}, "
            f"state={self.state})>"
        )

    @validates("state")
    def validate_state(self, _key, value: str) -> str:
        if value not in OrganizationUserState._value2member_map_:
            raise AppValidationError(f"Invalid state {value}")
        return value

    @validates("work_scope")
    def validate_work_scope(self, _key, value: str) -> str:
        if value not in WorkScope._value2member_map_:
            raise AppValidationError(f"Invalid work scope {value}")
        return value
