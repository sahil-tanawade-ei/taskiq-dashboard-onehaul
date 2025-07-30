from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import validates, relationship

from app.constants.enums.rms_enums import RateDocumentState, RateDocumentType
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateDocument(PrimaryDbBaseModel):
    __tablename__ = "rate_documents"

    id = Column(Integer, primary_key=True)
    rate_detail_id = Column(Integer, ForeignKey("rate_details.id"), nullable=False, index=True)
    document_type = Column(String, nullable=False, index=True)
    document_url = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False, index=True)

    # ========== Relationships ==========
    rate_detail = relationship("RateDetail", back_populates="rate_documents")

    def __repr__(self):
        return (f"<RateDocument(id={self.id}, rate_detail_id={self.rate_detail_id}, "
                f"document_type={self.document_type}, document_url={self.document_url}, "
                f"state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        valid_states = RateDocumentState._value2member_map_
        if value not in valid_states:
            raise ValueError(f"State {value} is not valid")
        return value

    @validates("document_type")
    def validate_document_type(self, key, value):
        if value not in RateDocumentType._value2member_map_:
            raise ValueError(f"Document type {value} is not valid")
