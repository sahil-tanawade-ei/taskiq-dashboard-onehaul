from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SearchDocument(PrimaryDbBaseModel):
    __tablename__ = "search_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    search_id: Mapped[int] = mapped_column(Integer, ForeignKey("searches.id"), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String, nullable=False, index=False)
    url: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=False)

    ##relationships
    search: Mapped["Search"] = relationship('Search', foreign_keys=[search_id],
                                            back_populates="documents")

    def __repr__(self) -> str:
        return (
            f"<SearchDocument(id={self.id}, search_id={self.search_id}, "
            f"document_type={self.document_type}, url={self.url})>,"
            f" state={self.state}"
        )
