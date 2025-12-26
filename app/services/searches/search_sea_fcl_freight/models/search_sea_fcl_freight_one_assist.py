from datetime import datetime

from sqlalchemy import Integer, ForeignKey, DateTime, String, Float
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SearchSeaFclFreightOneAssist(PrimaryDbBaseModel):
    __tablename__ = 'search_sea_fcl_freight_one_assists'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    search_id: Mapped[int] = mapped_column(Integer, ForeignKey("searches.id"), nullable=False, index=True)
    sailing_from_date: Mapped[datetime] = mapped_column(DateTime, nullable=True, index=False)
    service_term: Mapped[str] = mapped_column(String, nullable=True, index=False)
    container_type: Mapped[str] = mapped_column(String, nullable=True, index=False)
    containers_attributes: Mapped[dict | list | None] = mapped_column(JSONB, nullable=True)
    max_weight_per_container: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume_commitment: Mapped[float | None] = mapped_column(Float, nullable=True)
    commodity_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_commodities.id'), nullable=True, index=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=False)


    #relationships
    search: Mapped["Search"] = relationship('Search', foreign_keys=[search_id])

    def __repr__(self) -> str:
        return (
            f"<SearchSeaFclFreightOneAssist(id={self.id}, search_id={self.search_id}, "
            f"service_term={self.service_term}, container_type={self.container_type})>"
        )
