from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.organization_enums import OrganizationState, OrganizationKycState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Organization(PrimaryDbBaseModel):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    legal_name: Mapped[str] = mapped_column(String, nullable=False)
    trade_name: Mapped[str] = mapped_column(String, nullable=False)
    country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    tax_number: Mapped[str] = mapped_column(String, nullable=False, index=True, unique=True)
    owning_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    kyc_state: Mapped[str] = mapped_column(String, default=OrganizationKycState.PENDING.value, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, default=OrganizationState.DRAFT.value, nullable=False, index=True)

    country: Mapped["TenantLocation"] = relationship("TenantLocation")
    owning_entity: Mapped["TenantEntity"] = relationship("TenantEntity", foreign_keys=[owning_entity_id])
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_id])
    organization_users: Mapped[list["OrganizationUser"]] = relationship(
        "OrganizationUser", back_populates="organization"
    )
    organization_personas: Mapped[list["OrganizationPersona"]] = relationship(
        "OrganizationPersona", back_populates="organization"
    )

    __table_args__ = (
        UniqueConstraint('tax_number', 'country_id', name='uq_organization_tax_number_country'),
    )

    def __repr__(self) -> str:
        return (
            f"<Organization(id={self.id}, legal_name={self.legal_name}, trade_name={self.trade_name}, "
            f"country_id={self.country_id}, state={self.state}, kyc_state={self.kyc_state})>"
            f"owning_entity_id={self.owning_entity_id}, owner_id={self.owner_id})>"
        )

    @validates("state")
    def validate_state(self, _key, value: str) -> str:
        if value not in OrganizationState._value2member_map_:
            raise ValueError(f"Invalid state: {value}.")
        return value

    @validates("kyc_state")
    def validate_kyc_state(self, _key, value: str | None) -> str | None:
        if value is not None and value not in OrganizationKycState._value2member_map_:
            raise ValueError(f"Invalid kyc_state: {value}.")
        return value
