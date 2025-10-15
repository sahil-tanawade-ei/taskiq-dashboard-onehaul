from typing import Union
from sqlalchemy import Integer, String, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RmsDataMatchingResult(PrimaryDbBaseModel):
    __tablename__ = "rms_data_matching_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    entity_sub_type: Mapped[str] = mapped_column(String, nullable=True)
    query: Mapped[str] = mapped_column(String, nullable=False)
    result: Mapped[dict] = mapped_column(JSON, nullable=True)
    matching_score: Mapped[float] = mapped_column(Float, nullable=True)
    state: Mapped[str] = mapped_column(nullable=False)

    def __repr__(self):
        return (
            f"<RmsDataMatchingResult(id={self.id}, entity_type={self.entity_type}, entity_sub_type={self.entity_sub_type},"
            f"query={self.query}, matching_score={self.matching_score}, state={self.state})>"
        )
