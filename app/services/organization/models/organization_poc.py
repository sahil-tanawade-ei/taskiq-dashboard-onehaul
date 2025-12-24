from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.constants.enums.organization_enums import OrganizationPocState


class OrganizationPoc(PrimaryDbBaseModel):
    __tablename__ = "organization_pocs"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    organization_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("organization_users.id"), nullable=True, index=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    primary_email: Mapped[str] = mapped_column(String, nullable=False, index=True)
    alternate_email: Mapped[str | None] = mapped_column(String, nullable=True)
    primary_mobile_number: Mapped[str | None] = mapped_column(String(15), nullable=True)
    primary_mobile_country_code: Mapped[str | None] = mapped_column(String(5), nullable=True)
    alternate_mobile_number: Mapped[str | None] = mapped_column(String(15), nullable=True)
    alternate_mobile_country_code: Mapped[str | None] = mapped_column(String(5), nullable=True)
    work_scope: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(
        String, default=OrganizationPocState.ACTIVE.value, nullable=False, index=True
    )

    organization_persona: Mapped["OrganizationPersona"] = relationship("OrganizationPersona")
    organization_user: Mapped["OrganizationUser | None"] = relationship(
        "OrganizationUser", foreign_keys=[organization_user_id]
    )

    def __repr__(self) -> str:
        return (
            f"<OrganizationPoc(id={self.id}, organization_persona_id={self.organization_persona_id}, "
            f"organization_user_id={self.organization_user_id}, name={self.name}, primary_email={self.primary_email}, "
            f"primary_mobile_number={self.primary_mobile_number}, state={self.state})>"
        )

