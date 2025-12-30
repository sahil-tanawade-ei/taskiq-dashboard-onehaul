from re import S
from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum

from app.constants.enums.organization_enums import OrganizationDocumentVerificationState, OrganizationPersonaState, OrganizationDocumentCategory, OrganizationDocumentType
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class OrganizationDocument(PrimaryDbBaseModel):
    __tablename__ = "organization_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_persona_id: Mapped[int] = mapped_column(
        ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    document_name: Mapped[str] = mapped_column(String, nullable=False)
    document_type: Mapped[OrganizationDocumentType] = mapped_column(String, nullable=False)
    document_category: Mapped[OrganizationDocumentCategory] = mapped_column(String, nullable=False)
    document_url: Mapped[str] = mapped_column(String, nullable=False)
    source_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    verification_state: Mapped[str] = mapped_column(
        String, default=OrganizationDocumentVerificationState.PENDING.value, nullable=False, index=True
    )
    state: Mapped[str] = mapped_column(
        String, default=OrganizationPersonaState.ACTIVE.value, nullable=False, index=True
    )

    organization_persona: Mapped["OrganizationPersona"] = relationship("OrganizationPersona")

    def __repr__(self) -> str:
        return (
            f"<OrganizationDocument(id={self.id}, organization_persona_id={self.organization_persona_id}, "
            f"document_name={self.document_name}, document_type={self.document_type}, "
            f"document_url={self.document_url}, verification_state={self.verification_state}, "
            f"state={self.state}, source_id={self.source_id}, source_type={self.source_type}, "
            f"document_category={self.document_category})>"
        )
