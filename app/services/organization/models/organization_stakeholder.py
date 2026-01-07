from sqlalchemy import ARRAY, Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class OrganizationStakeholder(PrimaryDbBaseModel):
    __tablename__ = "organization_stakeholders"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    organization_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("organization_users.id"), nullable=True, index=True
    )
    mapped_to: Mapped[str] = mapped_column(String, nullable=False)  # user, account
    stakeholder_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    stakeholder_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    stakeholder_rm_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)
    functional_mapping_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_user_functional_mappings.id"), nullable=True, index=True)
    service_type: Mapped[str | None] = mapped_column(String, nullable=True)  # sea_fcl_freight
    state: Mapped[str] = mapped_column(String, default=OrganizationStakeholderState.ACTIVE.value, nullable=False, index=True)  # active | inactive
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    organization_persona: Mapped["OrganizationPersona"] = relationship("OrganizationPersona")
    organization_user: Mapped["OrganizationUser | None"] = relationship("OrganizationUser", foreign_keys=[organization_user_id])
    stakeholder: Mapped["User"] = relationship("User", foreign_keys=[stakeholder_id])
    functional_mapping: Mapped["TenantUserFunctionalMapping | None"] = relationship("TenantUserFunctionalMapping", foreign_keys=[functional_mapping_id])

    def __repr__(self) -> str:
        return (
            f"<OrganizationStakeholder(id={self.id}, organization_persona_id={self.organization_persona_id}, "
            f"stakeholder_id={self.stakeholder_id}, stakeholder_type={self.stakeholder_type}, state={self.state})>"
        )

    @validates("state")
    def validate_state(self, _key, value: str) -> str:
        if value not in OrganizationStakeholderState._value2member_map_:
            raise AppValidationError(f"Invalid state {value}")
        return value

