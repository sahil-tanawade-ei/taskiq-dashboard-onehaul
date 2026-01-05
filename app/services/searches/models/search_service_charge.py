from sqlalchemy import ARRAY, Float, Integer, String, and_
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship, validates

from app.constants.enums.searches_enums import SearchState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode


class SearchServicesCharge(PrimaryDbBaseModel):
    __tablename__ = 'search_service_charges'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_id: Mapped[int] = mapped_column(
        nullable=False, index=True
    )

    service_type: Mapped[str] = mapped_column(String, nullable=False, index=False)

    charge_code: Mapped[str | None] = mapped_column(String, nullable=True)
    charge_code_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    unit: Mapped[str | None] = mapped_column(String, nullable=True)

    unit_price: Mapped[float | None] = mapped_column(Float, nullable=False, default=0.0)
    total_price: Mapped[float | None] = mapped_column(Float, nullable=False, default=0.0)

    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    buy_price_currency: Mapped[str | None] = mapped_column(String, nullable=False)
    buy_price: Mapped[float | None] = mapped_column(Float, nullable=False)

    base_price: Mapped[float | None] = mapped_column(Float, nullable=True, default=0.0)

    included_charge_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)

    state: Mapped[str] = mapped_column(String, nullable=False, index=True, default=SearchState.ACTIVE.value)

    base_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    base_margin_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    general_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    general_margin_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    demand_margin: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    demand_margin_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    standard_sell_price: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)

    exchange_rate_delta_amount: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)

    # Relationships can be defined here if needed

    charge_detail: Mapped["TenantChargeCode"] = relationship(
        "TenantChargeCode",
        primaryjoin=and_(
            foreign(charge_code) == TenantChargeCode.code
        ),
        uselist=False,
    )


    def __repr__(self) -> str:
        return (
            f"<SearchServicesCharge(id={self.id}, service_id={self.service_id}, "
            f"charge_code={self.charge_code}, value={self.value})>"
        )

    @validates('included_charge_ids')
    def validate_included_charge_ids(self, key: str, value):
        if value is None:
            return value
        if not isinstance(value, (list, tuple)):
            raise AppValidationError('included_charge_ids must be an array of integers')
        for v in value:
            if not isinstance(v, int):
                raise AppValidationError('included_charge_ids must contain only integers')
        return list(value)

    @validates('service_type', 'charge_code', 'currency', 'unit')
    def validate_strings(self, key: str, val: str | None):
        if val is None:
            return val
        if not isinstance(val, str):
            raise AppValidationError(f"{key} must be a string")
        return val

    @validates('value')
    def validate_value(self, key: str, val):
        if val is None:
            return val
        try:
            v = float(val)
        except Exception:
            raise AppValidationError(f"{key} must be a number")
        return v
