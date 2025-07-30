from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy import String, Integer, ForeignKey

from app.constants.enums.rms_enums import RateDocumentState, RateDocumentType
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateDocument(PrimaryDbBaseModel):
    __tablename__ = "rate_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    document_url: Mapped[str] = mapped_column(String, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ========== Relationships ==========
    rate_detail: Mapped["RateDetail"] = relationship(back_populates="rate_documents")

    def __repr__(self):
        return (
            f"<RateDocument(id={self.id}, rate_detail_id={self.rate_detail_id}, "
            f"document_type={self.document_type}, document_url={self.document_url}, "
            f"state={self.state})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in RateDocumentState._value2member_map_:
            raise ValueError(f"State {value} is not valid")
        return value

    @validates("document_type")
    def validate_document_type(self, key, value: str) -> str:
        if value not in RateDocumentType._value2member_map_:
            raise ValueError(f"Document type {value} is not valid")
        return value
