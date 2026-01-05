from datetime import datetime

from sqlalchemy import ARRAY, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Search(PrimaryDbBaseModel):
    __tablename__ = "searches"

    id: Mapped[int] = mapped_column(primary_key=True)

    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    organization_persona_id: Mapped[int] = mapped_column(ForeignKey("organization_personas.id"), nullable=True, index=True)
    organization_user_id: Mapped[int] = mapped_column(ForeignKey("organization_users.id"), nullable=False, index=True)

    primary_service: Mapped[str] = mapped_column(String, nullable=False, index=True)
    services: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    search_type: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    expired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Relationships
    organization: Mapped["Organization"] = relationship('Organization', foreign_keys=[organization_id])
    organization_user: Mapped["OrganizationUser"] = relationship('OrganizationUser', foreign_keys=[organization_user_id])
    organization_persona: Mapped["OrganizationPersona"] = relationship('OrganizationPersona', foreign_keys=[organization_persona_id])
    created_by_user: Mapped["User"] = relationship('User', foreign_keys=[created_by_user_id])
    documents: Mapped[list["SearchDocument"]] = relationship(
        "SearchDocument", back_populates="search", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<Search(id={self.id}, organization_id={self.organization_id}, "
            f"primary_service={self.primary_service}, search_type={self.search_type})>"
        )

    @validates("primary_service")
    def validate_primary_service(self, key: str, value: str) -> str:
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(f"Primary service {value} is not valid")
        return value

    @validates("services")
    def validate_services(self, key: str, value: list[str] | None) -> list[str] | None:
        if value is None:
            return value
        for svc in value:
            if svc not in ServiceType._value2member_map_:
                raise AppValidationError(f"Service {svc} in services is not valid")
        return value
