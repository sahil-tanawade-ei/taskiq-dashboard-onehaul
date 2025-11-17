from sqlalchemy import Integer, String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from utility_app.extensions.base_model_mixin import BaseModelMixin


class TenantOnefxExchangeRate(BaseModelMixin):
    __tablename__ = "tenant_onefx_exchange_rates"

    # =========================== Columns ===========================
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    from_currency: Mapped[str] = mapped_column(String, nullable=False, index=True)
    to_currency: Mapped[str] = mapped_column(String, nullable=False, index=True)
    rate: Mapped[float] = mapped_column(Float, nullable=False)
    source: Mapped[str] = mapped_column(String, nullable=False, index=True)
    utility_onefx_exchange_rate_id: Mapped[int] = mapped_column(Integer, nullable=False)

    # =========================== Representations ===========================

    def __repr__(self):
        return (
            f"<TenantOnefxExchangeRate id={self.id} from_currency={self.from_currency}"
            f" to_currency={self.to_currency} rate={self.rate} source={self.source}"
            f" utility_onefx_exchange_rate_id={self.utility_onefx_exchange_rate_id}>"
        )
