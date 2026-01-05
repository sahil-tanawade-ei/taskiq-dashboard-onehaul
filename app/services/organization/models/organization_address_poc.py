from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.enums.organization_enums import OrganizationAddressPocState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class OrganizationAddressPoc(PrimaryDbBaseModel):
    __tablename__ = "organization_address_pocs"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_address_id: Mapped[int] = mapped_column(
        ForeignKey("organization_addresses.id"), nullable=False, index=True
    )
    organization_poc_id: Mapped[int] = mapped_column(ForeignKey("organization_pocs.id"), nullable=False, index=True)
    state: Mapped[str] = mapped_column(
        String, default=OrganizationAddressPocState.ACTIVE.value, nullable=False, index=True
    )

    address: Mapped["OrganizationAddress"] = relationship(
        "OrganizationAddress", foreign_keys=[organization_address_id]
    )
    poc: Mapped["OrganizationPoc"] = relationship("OrganizationPoc", foreign_keys=[organization_poc_id])

    def __repr__(self) -> str:
        return (
            f"<OrganizationAddressPoc(id={self.id}, organization_address_id={self.organization_address_id}, "
            f"organization_poc_id={self.organization_poc_id}, state={self.state})>"
        )

